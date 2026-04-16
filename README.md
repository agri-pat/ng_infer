# Text Diffusion Mamba API Server

## Overview

A FastAPI based server that serves a diffusion-powered text generation model using Mamba-SSM and PyTorch. The server supports GPU acceleration via CUDA with a CPU fallback.

## Quickstart

## Usage Example

Below is a minimal example of how to call the chat completion endpoint using the FastAPI `TestClient`.

```python
from fastapi.testclient import TestClient
from src.main import app

client = TestClient(app)

payload = {
    "model": "test-model",
    "messages": [{"role": "user", "content": "Hello, world!"}],
    "temperature": 0.7,
    "max_tokens": 64,
}

response = client.post("/v1/chat/completions", json=payload)
print(response.status_code)
print(response.json())
```

The response follows the OpenAI chat completions schema.

## Troubleshooting

- **Import errors for `torch` or `mamba_ssm`**: The project uses mocks for these heavy dependencies in tests. Ensure you have the optional packages installed only if you plan to run the model locally.
- **Endpoint returns 500**: Check the server logs for `GenerationError`. The stub implementation should never raise this, but custom model code may.
- **Test failures due to missing environment variables**: The server reads configuration from `.env`. For testing, defaults are used, but you may need to set `MODEL_PATH` if you load a real tokenizer.

## Project Structure

```text
project_root/
├─ src/
│  └─ __init__.py
├─ tests/
│  ├─ __init__.py
│  ├─ contract/
│  │  └─ __init__.py
│  ├─ integration/
│  │  └─ __init__.py
│  ├─ performance/
│  │  └─ __init__.py
│  └─ unit/
│     └─ __init__.py
├─ scripts/
├─ models/
├─ requirements.txt
├─ pyproject.toml
├─ .env.example
└─ README.md
```

1. **Clone the repository**
   ```bash
   git clone <repo-url>
   cd ng_infer
   ```
2. **Create a virtual environment and install dependencies**
   ```bash
   python -m venv .venv
   source .venv/bin/activate
   pip install -r requirements.txt
   ```
3. **Configure environment variables**
   ```bash
   cp .env.example .env
   # Edit .env with appropriate values
   ```
4. **Run the server**
   ```bash
   uvicorn main:app --host $HOST --port $PORT
   ```
5. **Run tests**
   ```bash
   pytest
   ```

## Project Structure

```
project_root/
├─ src/
│  └─ __init__.py
├─ tests/
│  ├─ __init__.py
│  ├─ contract/
│  │  └─ __init__.py
│  ├─ integration/
│  │  └─ __init__.py
│  └─ unit/
│     └─ __init__.py
├─ scripts/
├─ models/
├─ requirements.txt
├─ pyproject.toml
├─ .env.example
└─ README.md
```

## License

MIT
