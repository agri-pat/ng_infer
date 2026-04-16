# Data Model: Text Diffusion Mamba API Server

**Feature**: Text Diffusion Mamba API Server
**Date**: 2026-04-16
**Phase**: 1 - Design

## Overview

This document defines the data structures and entities used by the DiffuMamba API server. Entities are organized by component (API layer, Model layer, Diffusion process) with their relationships and validation rules.

## API Layer Entities

### ChatCompletionRequest

**Purpose**: Represents the HTTP request payload for text generation

**Fields**:
```python
{
    "model": str,                    # Model identifier (e.g., "diffumamba-v1")
    "messages": [                    # Array of message objects
        {
            "role": str,             # "system", "user", or "assistant"
            "content": str           # Message text content
        }
    ],
    "temperature": float,            # Sampling temperature (0.0-2.0)
    "top_p": float,                  # Top-p sampling parameter
    "max_tokens": int,               # Maximum output length
    "stream": bool                   # Stream mode flag (future extension)
}
```

**Validation Rules**:
- `model`: Non-empty string, must match registered model identifier
- `messages`: Non-empty array, each message must have valid `role` and `content`
- `temperature`: 0.0 <= value <= 2.0, default 1.0
- `top_p`: 0.0 <= value <= 1.0, default 0.95
- `max_tokens`: Positive integer (>=1), default 100
- `stream`: Boolean (reserved for future, must be false for now)

**Edge Cases**:
- Empty messages array: REJECT with 400 Bad Request
- Invalid role ("modifier"): REJECT with 400 Bad Request
- Negative temperature or top_p: REJECT with 400 Bad Request
- Zero max_tokens: REJECT with 400 Bad Request

**Related Requirements**: FR-001, FR-002, FR-009

---

### ChatCompletionResponse

**Purpose**: Represents the HTTP response payload for text generation

**Fields**:
```python
{
    "id": str,                       # Unique request identifier
    "object": str,                   # "chat.completion"
    "created": int,                  # Unix timestamp in seconds
    "model": str,                    # Model identifier
    "choices": [                     # Array of generated completions
        {
            "index": int,            # Choice index (0 for single output)
            "message": {
                "role": str,         # "assistant"
                "content": str       # Generated text
            },
            "finish_reason": str     # "stop", "length", or "error"
        }
    ],
    "usage": {                       # Token usage statistics
        "prompt_tokens": int,        # Number of tokens in input
        "completion_tokens": int,    # Number of tokens generated
        "total_tokens": int          # Total tokens (prompt + completion)
    }
}
```

**Validation Rules**:
- `id`: Non-empty string, unique per request
- `object`: Must be "chat.completion"
- `choices`: Non-empty array (at least one choice required)
- `message`: Must have role "assistant" and non-empty content
- `finish_reason`: Valid enum ["stop", "length", "error"]
- `usage`: All fields must be non-negative integers

**Edge Cases**:
- Multiple choices: SUPPORTED (for future multimodal extensions)
- Empty content in message: REJECT with 500 Internal Error
- Invalid finish_reason: REJECT with 500 Internal Error
- Negative token counts: REJECT with 500 Internal Error

**Related Requirements**: FR-004, FR-009, FR-010

---

### Message

**Purpose**: Represents a single message in the conversation

**Fields**:
```python
{
    "role": str,                     # "system", "user", or "assistant"
    "content": str                   # Message text content
}
```

**Validation Rules**:
- `role`: Must be one of ["system", "user", "assistant"]
- `content`: Non-empty string

**Edge Cases**:
- Empty content: REJECT with 400 Bad Request
- Unknown role: REJECT with 400 Bad Request

**Related Requirements**: FR-002

---

## Model Layer Entities

### DiffuMambaEngine

**Purpose**: Core engine class that manages model loading and generation

**State**:
- `model`: Loaded PyTorch model (Mamba-2 architecture)
- `tokenizer`: Tokenizer instance
- `device`: CUDA device reference
- `dtype`: Model dtype (float16)
- `diffusion_steps`: Number of diffusion iterations (default 50)
- `status`: Current state ("idle", "loading", "ready", "error")

**Methods**:
```python
class DiffuMambaEngine:
    async def initialize(self) -> None
        # Load model and tokenizer into memory
        # Set device to CUDA (mapped from runtime)

    async def generate(self, prompt: str, max_tokens: int) -> str
        # Parse prompt
        # Initialize noise tensor
        # Run reverse diffusion loop
        # Decode tokens to text
        # Return generated text

    async def cleanup(self) -> None
        # Delete model and tokenizer
        # Clear CUDA cache
        # Set status to "idle"
```

**Validation Rules**:
- Cannot generate when status != "ready"
- Must initialize before first generate call
- Cleanup called on server shutdown

**Edge Cases**:
- Generation interrupted by cleanup: Return partial completion
- Model loading failure: Raise exception with clear error message
- Empty generation: Return empty string (no truncation)

**Related Requirements**: FR-006, FR-007, FR-008

---

## Diffusion Process Entities

### NoiseTensor

**Purpose**: Represents the noisy sequence during diffusion steps

**Structure**:
- Shape: [batch_size, sequence_length]
- Type: torch.Tensor
- Dtype: torch.float16
- Device: CUDA

**Lifecycle**:
1. Initialize with Gaussian noise (mean=0, std=1)
2. At each diffusion step, update tensor based on model prediction
3. Final iteration yields clean text

**Validation**:
- Must be on same device as model
- Must match model dtype
- Cannot be None after initialization

**Related Requirements**: FR-003

---

### DiffusionStep

**Purpose**: Represents a single step in the reverse diffusion process

**Fields**:
```python
{
    "timestep": int,                 # Current diffusion step (0 to T)
    "denoised_output": float16_tensor,  # Predicted clean text
    "noise": float16_tensor,         # Current noise level
    "velocity": float16_tensor       # Estimated noise velocity
}
```

**Validation Rules**:
- Timestep decreases from T to 0 across iterations
- `denoised_output` and `noise` must be same shape and dtype
- `velocity` is derived from model prediction

**Related Requirements**: FR-003

---

## Token Usage Entity

### TokenUsage

**Purpose**: Tracks token consumption for request/response

**Fields**:
```python
{
    "prompt_tokens": int,            # Count of input tokens
    "completion_tokens": int,        # Count of generated tokens
    "total_tokens": int              # Sum of prompt + completion
}
```

**Validation Rules**:
- All fields must be non-negative integers
- `total_tokens` must equal `prompt_tokens` + `completion_tokens`
- Must be accurate within ±1 due to tokenization rounding

**Related Requirements**: FR-010

---

## Session Context Entity

### SessionContext

**Purpose**: Maintains cumulative state for multi-turn conversations

**State**:
- `messages`: List of message objects (full history)
- `last_prompt`: Cached prompt string
- `token_count`: Total tokens in current session

**Methods**:
```python
class SessionContext:
    def add_message(self, role: str, content: str) -> None
        # Append message to history

    def get_conversation(self) -> str
        # Convert messages to single string prompt

    def get_token_count(self) -> int
        # Return total tokens processed
```

**Validation**:
- Must accumulate all messages in correct order
- Must not lose context between requests
- Must track token budget accurately

**Edge Cases**:
- Very long conversation history (>1000 messages): Clamp to 1000 most recent messages
- Empty conversation: Return empty string (single-turn scenario)

**Related Requirements**: FR-004, FR-010

---

## Relationships

```
ChatCompletionRequest
    └──> Message (0 or more)
        └──> SessionContext (aggregates messages)

SessionContext
    └──> prompt (string)
        └──> DiffuMambaEngine.generate()
            └──> NoiseTensor (throughout diffusion)
            └──> TokenUsage (post-generation)
```

---

## Data Flow Diagram

```
Client Request (JSON)
    ↓
ChatCompletionRequest (Pydantic model)
    ↓
SessionContext (accumulates messages)
    ↓
prompt string (extracted from messages)
    ↓
DiffuMambaEngine.generate()
    ↓
NoiseTensor (initialized)
    ↓
[diffusion_steps × reverse diffusion loop]
    ↓
final_tensor
    ↓
decode to text
    ↓
ChatCompletionResponse (JSON)
    ↓
TokenUsage (statistics)
    ↓
Client Response
```

---

## Validation Matrix

| Entity | Input Validation | Output Validation | Edge Cases Handled |
|--------|------------------|-------------------|-------------------|
| ChatCompletionRequest | Role, temperature, max_tokens ranges, non-empty messages | Valid JSON, proper 200/400/500 responses | Empty array, invalid enums |
| ChatCompletionResponse | Choice count, content non-empty | Valid JSON schema | Empty content, invalid finish_reason |
| DiffuMambaEngine | Initialize before generate, status check | Returns generated text | Interruption during generation |
| SessionContext | Message order, length limits | Maintains history correctly | Long history truncation |

---

## State Transitions

### DiffuMambaEngine State Machine

```
[idle] → [loading] → [ready] → [busy] → [ready]
                                  ↓
                                [error]
```

- **idle**: Engine not initialized
- **loading**: Model loading (async)
- **ready**: Engine ready for generation
- **busy**: Generation in progress
- **error**: Error occurred during operation

**Transitions**:
- idle → loading: On `initialize()` call
- loading → ready: On successful model load
- ready → busy: On `generate()` start
- busy → ready: On `generate()` completion
- busy → error: On generation exception
- ready → idle: On `cleanup()`

**Related Requirements**: FR-006, FR-007
