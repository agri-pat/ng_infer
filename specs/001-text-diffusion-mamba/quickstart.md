# Quickstart: Text Diffusion Mamba API Server

**Feature**: Text Diffusion Mamba API Server
**Date**: 2026-04-16
**Audience**: Developers integrating the API server

## Overview

This guide helps you quickly set up and use the DiffuMamba text generation API server. The server provides an OpenAI-compatible `/v1/chat/completions` endpoint that generates text using a non-autoregressive diffusion model with Mamba-2 backbone.

## Prerequisites

### System Requirements

- **Python**: 3.11 or higher
- **Hardware**: Linux server with dual GPU support (NVidia or ROCm)
- **GPU**: CUDA-capable GPU with at least 16GB VRAM per GPU
- **Memory**: 32GB+ system RAM recommended
- **Disk**: 2GB free space for model weights and dependencies

### Software Dependencies

- **PyTorch**: 2.0+ with CUDA 11.8+ support
- **mamba_ssm**: Latest version from PyPI
- **FastAPI**: 0.100+ for API server
- **Uvicorn**: 0.23+ for ASGI server

### Required Files

- `requirements.txt` (provided with project)
- `src/main.py` (application entry point)
- `src/engine.py` (diffusion model engine)
- `src/schemas.py` (Pydantic models)

## Installation

### 1. Clone or Download Project

```bash
# If using git
git clone <repository-url>
cd ng_infer

# Or download and extract ZIP archive
unzip ng_infer.zip
cd ng_infer
```

### 2. Create Virtual Environment

```bash
python3.11 -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
```

### 3. Install Dependencies

```bash
pip install --upgrade pip
pip install -r requirements.txt
```

**Expected output**:
```
Successfully installed fastapi uvicorn pydantic python-multipart mamba_ssm torch torchaudio
...
```

### 4. Download Model Weights

The DiffuMamba model weights must be downloaded separately. Place them in the project directory:

```bash
# Create weights directory
mkdir -p models/diffumamba

# Download weights (example - replace with actual URL)
wget https://example.com/diffumamba-v1/weights.pt -P models/diffumamba/

# Extract if necessary
tar -xzf models/diffumamba/weights.tar.gz -C models/diffumamba/
```

**Note**: Update `src/config.py` with the actual model path:
```python
MODEL_PATH = "models/diffumamba/weights.pt"
```

### 5. Verify CUDA Setup

```bash
python -c "import torch; print(f'CUDA available: {torch.cuda.is_available()}'); print(f'CUDA device: {torch.cuda.get_device_name(0)}')"
```

**Expected output** (success):
```
CUDA available: True
CUDA device: NVIDIA A100-SXM4-40GB
```

## Running the Server

### Option 1: Direct Execution

```bash
python src/main.py
```

**Expected output**:
```
Starting DiffuMamba API Server...
Loading model weights...
Initializing Mamba-2 selective scan kernels...
Model loaded successfully!
Uvicorn running at http://localhost:8000
Press Ctrl+C to shut down
```

### Option 2: Using Uvicorn (Production)

```bash
uvicorn src.main:app --host 0.0.0.0 --port 8000 --workers 1 --log-level info
```

**Production flags**:
- `--workers`: Number of worker processes (increase with load)
- `--host`: Bind to all interfaces (0.0.0.0) for external access
- `--reload`: Enable hot reload during development

### Option 3: Using Run Script (Recommended)

Create `scripts/run_server.sh`:
```bash
#!/bin/bash
set -e

# Activate virtual environment
source venv/bin/activate

# Start server
python src/main.py
```

Make executable:
```bash
chmod +x scripts/run_server.sh
```

Run:
```bash
./scripts/run_server.sh
```

## Testing the Server

### 1. Quick Test with curl

```bash
curl -X POST http://localhost:8000/v1/chat/completions \
  -H "Content-Type: application/json" \
  -d '{
    "model": "diffumamba-v1",
    "messages": [
      {"role": "system", "content": "You are a helpful assistant."},
      {"role": "user", "content": "Write a 2-line poem about AI."}
    ],
    "temperature": 1.0,
    "max_tokens": 50
  }'
```

**Expected response**:
```json
{
  "id": "cmpl-xyz123",
  "object": "chat.completion",
  "created": 1715679800,
  "model": "diffumamba-v1",
  "choices": [
    {
      "index": 0,
      "message": {
        "role": "assistant",
        "content": "Electric dreams flow through wires,\nAI explores infinite horizons."
      },
      "finish_reason": "stop"
    }
  ],
  "usage": {
    "prompt_tokens": 18,
    "completion_tokens": 10,
    "total_tokens": 28
  }
}
```

### 2. Test with Python

```python
import requests

# Configuration
API_URL = "http://localhost:8000/v1/chat/completions"

# Request payload
payload = {
    "model": "diffumamba-v1",
    "messages": [
        {"role": "user", "content": "Explain quantum computing in simple terms."}
    ],
    "max_tokens": 100
}

# Send request
response = requests.post(API_URL, json=payload)
result = response.json()

# Print output
print(f"Generated: {result['choices'][0]['message']['content']}")
print(f"Tokens used: {result['usage']}")
```

### 3. Test Error Handling

**Invalid request**:
```bash
curl -X POST http://localhost:8000/v1/chat/completions \
  -H "Content-Type: application/json" \
  -d '{"messages": []}'  # Empty messages array
```

**Expected 400 response**:
```json
{
  "error": {
    "message": "messages array must be non-empty",
    "type": "invalid_request_error",
    "code": "invalid_messages"
  }
}
```

## Configuration

### Environment Variables

Create `.env` file:
```bash
MODEL_PATH=/path/to/models/diffumamba/weights.pt
CUDA_DEVICE=0
DIFFUSION_STEPS=50
TEMPERATURE=1.0
MAX_TOKENS=100
```

Load in `src/main.py`:
```python
import os
from dotenv import load_dotenv

load_dotenv()

MODEL_PATH = os.getenv("MODEL_PATH", "models/diffumamba/weights.pt")
CUDA_DEVICE = int(os.getenv("CUDA_DEVICE", 0))
```

### config.py Settings

Edit `src/config.py`:

```python
class Config:
    MODEL_PATH: str = "models/diffumamba/weights.pt"
    CUDA_DEVICE: int = 0
    DIFFUSION_STEPS: int = 50
    TEMPERATURE: float = 1.0
    MAX_TOKENS: int = 100
    BATCH_SIZE: int = 1
```

## Performance Tuning

### Optimizing for Dual GPUs

**Edit `src/engine.py`**:
```python
# Use float16 for dual GPU optimization
dtype = torch.float16

# Set to first GPU
device = torch.device(f"cuda:{0}")  # Or use CUDA_VISIBLE_DEVICES env var

# Load model
model = model.to(device).to(dtype)
```

### Adjusting Diffusion Steps

Faster generation (fewer steps, lower quality):
```python
DIFFUSION_STEPS = 20
```

Better quality (more steps, slower generation):
```python
DIFFUSION_STEPS = 100
```

**Trade-off**: Each step increases generation time linearly.

### Temperature and Sampling

**More deterministic**:
```python
"temperature": 0.3,
"top_p": 0.9
```

**More creative**:
```python
"temperature": 1.5,
"top_p": 1.0
```

## Troubleshooting

### Issue: "CUDA device not available"

**Solution**:
```bash
# Check CUDA availability
python -c "import torch; print(torch.cuda.is_available())"

# If False, install CUDA toolkit:
# https://developer.nvidia.com/cuda-downloads
```

### Issue: Model loading timeout

**Solution**:
```bash
# Reduce diffusion steps temporarily
export DIFFUSION_STEPS=25

# Or check VRAM availability
nvidia-smi  # For NVidia GPUs
rocm-smi  # For ROCm GPUs
```

### Issue: Out of Memory Error

**Solution**:
```python
# Reduce batch size in config.py
BATCH_SIZE = 1  # Or use FP32 instead of FP16
```

### Issue: Slow generation

**Solutions**:
1. Reduce `DIFFUSION_STEPS` (20-50 is reasonable range)
2. Increase GPU batch size (if supported)
3. Use faster PyTorch optimizations:
```python
torch.backends.cuda.matmul.allow_tf32 = True
torch.backends.cudnn.allow_tf32 = True
```

## Next Steps

- 📖 [API Contract](contracts/api-contract.md) - Detailed API documentation
- 🔧 [Configuration Guide](../plan.md#configuration) - Advanced configuration options
- 🧪 [Testing Guide](../plan.md#testing-strategy) - How to write tests
- 📚 [Architecture Overview](../data-model.md) - Data structures and components

## Support

For issues or questions:
1. Check the [Troubleshooting](#troubleshooting) section
2. Review [API Contract](contracts/api-contract.md) for endpoint details
3. Submit issue on GitHub repository
