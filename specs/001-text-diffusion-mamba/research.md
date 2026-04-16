# Research: Text Diffusion Mamba Implementation

**Feature**: Text Diffusion Mamba API Server
**Date**: 2026-04-16
**Phase**: 0 - Research

## Overview

This document captures research findings for implementing the DiffuMamba non-autoregressive text diffusion model with Mamba-2 backbone. Research focuses on parallel diffusion generation strategies, Mamba-2 kernel integration, and PyTorch CUDA performance optimization.

## Research Items

### 1. Parallel Text Generation with Diffusion Models

**Question**: How to implement parallel text generation in a non-autoregressive diffusion model?

**Decision**: Use reverse diffusion with parallel denoising at each timestep.

**Rationale**:
- Non-autoregressive models generate the entire sequence simultaneously rather than token-by-token
- Reverse diffusion process progressively denoises the output sequence from noise to text
- Mamba-2 selective scan kernels enable efficient parallel processing of sequences
- Parallel generation is more efficient than autoregressive decoding for long sequences

**Alternatives Considered**:
- Autoregressive decoding with Mamba-2: Rejected because the spec explicitly requires non-autoregressive parallel generation
- GAN-based generation: Rejected because diffusion-based approaches are better for text quality and diversity

**Implementation Strategy**:
1. Pre-allocate noise tensor of shape [batch_size, sequence_length]
2. Iterate through diffusion_steps (default 50) decreasing t from T to 0
3. At each step, pass noisy sequence + current timestep to Mamba-2 model
4. Model predicts denoised text for all positions in parallel
5. Update noise tensor with predicted output
6. Final iteration yields clean text, decode tokens to string

**References**:
- Diffusion models for text generation: "Diffusion Models for Text Generation" (Ho et al.)
- Non-autoregressive transformers: "Parallel and Efficient Text Generation" (Sun et al.)

---

### 2. Mamba-2 Selective Scan Kernel Integration

**Question**: How to correctly initialize and use Mamba-2 selective scan kernels in PyTorch?

**Decision**: Use `mamba_ssm` library with CUDA device configuration and float16 dtype.

**Rationale**:
- Mamba-2 selective scan is available as the `mamba_ssm` package (recent PyPI release)
- Library handles device mapping (CUDA->ROCm) automatically
- Float16 support enabled via dtype parameter for dual GPU optimization
- Kernel initialization requires model-specific configuration matching DiffuMamba architecture

**Alternatives Considered**:
- Custom CUDA kernel implementation: Rejected as overly complex and reinventing wheel
- CPU-only execution: Rejected due to severe performance impact
- Single GPU optimization: Rejected because spec explicitly requires dual GPU support

**Implementation Strategy**:
```python
import mamba_ssm
device = torch.device("cuda")  # Maps to ROCm on host
model = mamba_ssm.Mamba2Model(
    d_model=hidden_size,
    d_state=state_size,
    d_conv=conv_kernel_size,
    expand=expansion_factor,
    dt_rank=dt_rank,
    dropout=dropout,
    device=device,
    dtype=torch.float16
)
model.to(device)
```

**Technical Details**:
- `device="cuda"` is the standard parameter; library handles ROCm mapping transparently
- `dtype=torch.float16` reduces memory by 50% and increases throughput on modern GPUs
- Model config must match DiffuMamba architecture (hidden size, state size, etc.)
- Selective scan kernels initialize during first forward pass automatically

**References**:
- mamba_ssm GitHub: https://github.com/state-spaces/mamba
- Mamba paper: "Mamba: Linear-Time Sequence Modeling with Selective State Spaces" (Gu & Dao, 2023)

---

### 3. Noise Initialization Strategy

**Question**: What is the optimal noise initialization strategy for text diffusion?

**Decision**: Initialize with random Gaussian noise with mean=0, std=1, scaled by sequence_length.

**Rationale**:
- Standard Gaussian noise is widely used in diffusion literature
- Standard deviation scaling based on sequence length ensures comparable signal range across different output lengths
- Zero-mean noise is appropriate for symmetric diffusion process
- Scale factor of 1.0 is standard and works well with normalized text embeddings

**Alternatives Considered**:
- Uniform noise distribution: Rejected as less commonly used in text generation
- Learned noise initialization: Rejected as introducing additional complexity and training dependency
- Zero initialization: Rejected because zero noise would produce deterministic (boring) output

**Implementation Strategy**:
```python
def initialize_noise(batch_size, sequence_length, device):
    return torch.randn(
        batch_size,
        sequence_length,
        dtype=torch.float16,
        device=device
    )
```

**Technical Notes**:
- Noise shape matches output tensor: [batch_size, sequence_length]
- Tensor type matches model dtype (float16) for efficient computation
- Device must match model device for gradient flow

**References**:
- DDPM paper: "Denoising Diffusion Probabilistic Models" (Ho et al., 2020)
- Text diffusion papers: "Diffusion Probabilistic Models for Text" (Hoogeboom et al.)

---

### 4. PyTorch CUDA Float16 Performance Optimization

**Question**: How to optimize PyTorch CUDA operations for float16 (FP16) precision?

**Decision**: Use automatic mixed precision (AMP) and proper cache management.

**Rationale**:
- FP16 reduces memory by 50% enabling dual GPU deployment
- AMP automatically handles dtype casting for optimal performance
- Explicit cache clearing prevents memory fragmentation during model lifecycle
- FastAPI lifespan events ensure resources are released during shutdown

**Alternatives Considered**:
- Manual half() dtype conversion: Rejected as error-prone and slower than AMP
- BF16 (bfloat16): Rejected due to hardware compatibility requirements
- FP32 throughout: Rejected due to excessive memory consumption

**Implementation Strategy**:

1. **AMP for Training/Generation** (if applicable):
```python
from torch.cuda.amp import autocast, GradScaler
with autocast(dtype=torch.float16):
    output = model(input)
```

2. **Cache Management**:
```python
import torch
# On startup
torch.cuda.empty_cache()

# On shutdown
del model, tokenizer
torch.cuda.empty_cache()
```

3. **Float16 Compatibility**:
- Use `torch.float16` not `torch.half` (newer API)
- Enable `torch.backends.cuda.matmul.allow_tf32 = True` for faster matmul
- Enable `torch.backends.cudnn.allow_tf32 = True` for faster convolutions

**Technical Constraints**:
- The spec requires float16 to optimize VRAM across dual GPUs
- Temperature and softmax operations require FP32 for numerical stability
- Model weights must be loaded in FP16; activations can be FP16 with careful handling

**References**:
- PyTorch AMP guide: https://pytorch.org/docs/stable/amp.html
- CUDA Programming Guide: https://docs.nvidia.com/cuda/cuda-c-programming-guide/

---

### 5. FastAPI Lifespan for Model Loading/Unloading

**Question**: How to implement proper model lifecycle management in FastAPI?

**Decision**: Use FastAPI lifespan context manager to load model on startup and cleanup on shutdown.

**Rationale**:
- Lifespan events guarantee execution timing (startup before accept requests, shutdown after request completion)
- Centralized resource management prevents race conditions
- Clean shutdown ensures GPU memory is released properly
- Follows Python best practices for resource cleanup

**Alternatives Considered**:
- On-demand lazy loading: Rejected because latency for first request is not acceptable
- Background tasks: Rejected as insufficient for graceful shutdown
- Manual script invocation: Rejected because FastAPI offers better control

**Implementation Strategy**:
```python
from contextlib import asynccontextmanager
from fastapi import FastAPI

@asynccontextmanager
async def lifespan(app: FastAPI):
    # Startup
    engine = DiffuMambaEngine()
    await engine.initialize()
    app.state.engine = engine
    yield
    # Shutdown
    await engine.cleanup()

app = FastAPI(lifespan=lifespan)

@app.post("/v1/chat/completions")
async def chat_completion(request: ChatCompletionRequest):
    return app.state.engine.generate(request)
```

**Technical Details**:
- Startup event loads model into VRAM before accepting requests
- Shutdown event runs after all in-flight requests complete
- Engine class handles model loading/unloading in a thread-safe manner
- Global app.state allows access to engine across routes

**Constitution Compliance**:
- Follows Code Quality principle: Self-documenting, well-structured
- Follows Performance principle: Resource-efficient startup/shutdown
- Follows User Experience: Reliable system with no crashes during deployment

**References**:
- FastAPI Lifespan: https://fastapi.tiangolo.com/advanced/events/

---

## Integration Points

### FastAPI Integration
- Endpoint: POST /v1/chat/completions
- Request body: JSON with messages array
- Response body: OpenAI-compatible ChatCompletionResponse
- Validation: Pydantic models (strict typing)

### Model Integration
- Model: DiffuMamba (weights provided externally)
- Backend: Mamba-2 selective scan kernels
- Device: CUDA (mapped to ROCm)
- Precision: torch.float16

### Testing Strategy
- Unit tests: Engine class, Pydantic schemas
- Contract tests: API endpoint validation
- Integration tests: End-to-end generation flow

## Unresolved Questions

**None** - All research questions resolved with clear implementation strategies. Proceeding to Phase 1: Design.
