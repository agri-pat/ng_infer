# Task: Build `DiffuMamba` Standalone FastAPI Server

## Context
We need a standalone inference server that implements a non-autoregressive text diffusion model utilizing a bidirectional Mamba-2 backbone. The server must expose an OpenAI-compatible API endpoint so it can be seamlessly consumed by local multi-agent coding frameworks.

## Hardware & Environment Requirements
* **Framework:** FastAPI, Uvicorn, PyTorch.
* **Hardware:** Native PyTorch targeting the `cuda` device (which will map to ROCm on the host machine). The application must support `torch.float16` to optimize VRAM across dual GPUs.

## Implementation Details

### 1. Server Architecture
* Create a FastAPI application with a POST endpoint at `/v1/chat/completions`.
* Implement Pydantic models for the OpenAI API schema (`ChatCompletionRequest`, `Message`, `ChatCompletionResponse`).

### 2. The Model Engine (`engine.py`)
* Create a `DiffuMambaEngine` class initialized on startup.
* **Loading:** Load the tokenizer and initialize the DiffuMamba weights (using placeholder/configurable model paths). Ensure Mamba-2 selective scan kernels are correctly initialized on the target device.
* **Parallel Generation Logic:**
  - Parse the incoming `messages` array into a single string prompt.
  - Pre-allocate a tensor of purely structural noise (or `[MASK]` tokens) sized to `max_tokens`.
  - Implement the reverse diffusion loop: loop `diffusion_steps` (default 50) times, passing the noisy sequence and current timestep $t$ to the model to predict the denoised text in parallel.
  - Decode the final tensor and wrap it in the expected `ChatCompletionResponse` JSON format.

### 3. State & Resource Management
* Implement FastAPI lifespan events to load the model into VRAM on startup and gracefully delete the model and call `torch.cuda.empty_cache()` on shutdown to prevent VRAM fragmentation.

## Expected Output
A complete Python project structure containing:
* `main.py` (FastAPI routing and lifecycle)
* `engine.py` (PyTorch DiffuMamba implementation)
* `schemas.py` (Pydantic API models)
* `requirements.txt`