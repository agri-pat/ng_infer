# API Contract: OpenAI-Compatible Chat Completions

**Feature**: Text Diffusion Mamba API Server
**Date**: 2026-04-16
**Contract Type**: HTTP API Contract (REST/JSON)

## Overview

The DiffuMamba API server exposes a single HTTP POST endpoint compatible with the OpenAI Chat Completions API specification. This contract defines the request and response format, error handling, and operational semantics.

## Base URL

```
http://localhost:8000
```

## Endpoint

```
POST /v1/chat/completions
```

## Request Format

### HTTP Headers

```
Content-Type: application/json
Accept: application/json
```

### Request Body

```json
{
  "model": "diffumamba-v1",
  "messages": [
    {
      "role": "system",
      "content": "You are a helpful assistant."
    },
    {
      "role": "user",
      "content": "Write a poem about AI."
    }
  ],
  "temperature": 1.0,
  "top_p": 0.95,
  "max_tokens": 100,
  "stream": false
}
```

### Request Fields

| Field | Type | Required | Default | Description | Validation |
|-------|------|----------|---------|-------------|------------|
| `model` | string | Yes | - | Model identifier | Must match registered model |
| `messages` | array | Yes | - | Conversation messages | See Message object below |
| `temperature` | number | No | 1.0 | Sampling temperature (0-2) | 0.0 <= value <= 2.0 |
| `top_p` | number | No | 0.95 | Top-p sampling | 0.0 <= value <= 1.0 |
| `max_tokens` | integer | No | 100 | Max output length | >= 1 |
| `stream` | boolean | No | false | Stream mode (reserved) | Must be false |

### Message Object

| Field | Type | Required | Description | Validation |
|-------|------|----------|-------------|------------|
| `role` | string | Yes | Message sender | "system", "user", or "assistant" |
| `content` | string | Yes | Message text | Non-empty |

## Response Format

### Success Response (200 OK)

```json
{
  "id": "cmpl-abc123",
  "object": "chat.completion",
  "created": 1715679800,
  "model": "diffumamba-v1",
  "choices": [
    {
      "index": 0,
      "message": {
        "role": "assistant",
        "content": "The AI sings of circuits deep,\nDigital dreams in electric sleep."
      },
      "finish_reason": "stop"
    }
  ],
  "usage": {
    "prompt_tokens": 15,
    "completion_tokens": 12,
    "total_tokens": 27
  }
}
```

### Response Fields

| Field | Type | Description |
|-------|------|-------------|
| `id` | string | Unique request identifier (UUID format) |
| `object` | string | Always "chat.completion" |
| `created` | integer | Unix timestamp in seconds |
| `model` | string | Model identifier requested |
| `choices` | array | Generated completions (single element for now) |
| `usage` | object | Token usage statistics |

### Choice Object

| Field | Type | Description |
|-------|------|-------------|
| `index` | integer | Choice index (0 for single output) |
| `message` | object | Generated response message |
| `finish_reason` | string | Reason for completion |

### Finish Reason Enum

- `"stop"`: Normal completion (model generated end-of-sequence token)
- `"length"`: Reached `max_tokens` limit
- `"error"`: Generation error occurred (see error response)

### Usage Object

| Field | Type | Description |
|-------|------|-------------|
| `prompt_tokens` | integer | Tokens in input request |
| `completion_tokens` | integer | Tokens generated |
| `total_tokens` | integer | Sum of prompt + completion |

## Error Responses

### 400 Bad Request

**Description**: Invalid request format or parameters

```json
{
  "error": {
    "message": "messages array must be non-empty",
    "type": "invalid_request_error",
    "code": "invalid_messages"
  }
}
```

**Common Error Codes**:
- `invalid_messages`: Empty messages array
- `invalid_role`: Unknown message role
- `invalid_temperature`: Temperature out of range
- `invalid_max_tokens`: Max tokens <= 0
- `unsupported_stream`: Stream mode not supported yet

---

### 401 Unauthorized

**Description**: Authentication required (if enabled in future)

**Response**:
```json
{
  "error": {
    "message": "Authentication required",
    "type": "authentication_error"
  }
}
```

---

### 429 Too Many Requests

**Description**: Rate limit exceeded

**Response**:
```json
{
  "error": {
    "message": "Rate limit exceeded. Please try again later.",
    "type": "rate_limit_error",
    "code": "rate_limit_exceeded",
    "retry_after": 60
  }
}
```

---

### 500 Internal Server Error

**Description**: Server encountered an error

```json
{
  "error": {
    "message": "Model loading failed: CUDA device not available",
    "type": "internal_error",
    "code": "model_load_failed"
  }
}
```

**Common Error Codes**:
- `model_load_failed`: CUDA device not found or inaccessible
- `generation_error`: Model generation failed
- `tokenizer_error`: Tokenizer initialization failed
- `unexpected_error`: Unexpected server error

---

### 503 Service Unavailable

**Description**: Model not ready or server is under maintenance

**Response**:
```json
{
  "error": {
    "message": "Model is currently loading. Please try again in 10 seconds.",
    "type": "service_unavailable_error",
    "code": "model_loading"
  }
}
```

## Operational Behavior

### Initialization

1. Server starts and initializes DiffuMambaEngine
2. Model loads from disk into VRAM
3. Once model is loaded, endpoint accepts requests

**Status Indicators** (future enhancement):
- Health check endpoint: `/health`
- Returns "ready" when model loaded, "loading" otherwise

### Request Processing

1. **Validate Request**: Check for 400 errors immediately
2. **Parse Messages**: Convert message array to conversation string
3. **Generate**: Run reverse diffusion loop (default 50 steps)
4. **Decode**: Convert tokens back to text
5. **Count Tokens**: Estimate token counts using tokenizer
6. **Return**: Formulate response with usage statistics

### Generation Parameters

**Temperature** (0.0-2.0):
- Lower = more deterministic, focused outputs
- Higher = more diverse, creative outputs
- Default: 1.0 (balanced)

**Top-p** (0.0-1.0):
- Controls nucleus sampling
- Higher = more diverse, wider vocabulary
- Default: 0.95

**Max Tokens**:
- Maximum length of generated text
- Actual output may be shorter if model generates EOS token
- Constraint: System completes within 30s for 1000 tokens

### Token Budgeting

**Prompt Tokens**:
- Calculated by tokenizer using entire conversation
- Includes system, user, and assistant messages

**Completion Tokens**:
- Calculated by tokenizer using generated output
- Approximated during generation to manage expectations

**Total Tokens**:
- Sum of prompt + completion
- Used for rate limiting and usage tracking

## Contract Compliance

### OpenAI API Compatibility

This contract follows the OpenAI Chat Completions API specification:
- ✅ Request body structure matches OpenAI format
- ✅ Response body structure matches OpenAI format
- ✅ Error response format matches OpenAI format
- ✅ Field naming conventions match OpenAI
- ✅ Status code conventions match OpenAI

### Differences (Known Limitations)

| Feature | OpenAI Support | DiffuMamba Support | Notes |
|---------|----------------|-------------------|-------|
| Streaming | ✅ Supported | ❌ Not yet | Reserved in schema |
| Vision | ✅ Supported | ❌ Not supported | Multimodal not in scope |
| Function Calling | ✅ Supported | ❌ Not supported | Not in scope for v1 |
| Edits | ✅ Supported | ❌ Not supported | Not in scope for v1 |

## Testing Contract

### Contract Tests

All contract tests verify:
1. Request validation (schema, ranges, required fields)
2. Response schema compliance
3. Error code semantics
4. Status code correctness
5. OpenAI format compatibility

**Test Scenarios**:
- Valid request → Success response
- Empty messages → 400 Bad Request
- Invalid temperature → 400 Bad Request
- Model loading failure → 503 Service Unavailable
- Generation timeout → 500 Internal Error
- Token budget exceeded → 500 Internal Error (finish_reason: length)

## Future Extensions

### Stream Mode

**Status**: Reserved, not implemented in v1

**Planned Format**:
```
data: {"choices": [{"delta": {"content": "The"}}]}

data: {"choices": [{"delta": {"content": " AI"}}]}

data: {"choices": [{"delta": {"content": " sings"}}]}
...
```

**Implementation Plan**:
1. Add `stream: true` parameter
2. Use Server-Sent Events (SSE) format
3. Emit tokens as they are generated during diffusion

### Authentication

**Status**: Not implemented in v1

**Planned Format**:
- API key header: `Authorization: Bearer <api_key>`
- Token-based authentication
- Per-key rate limiting

## Security Considerations

### Rate Limiting

- Apply per-IP and per-user rate limits
- Default: 100 requests per minute
- Use `Retry-After` header for blocked requests

### Input Sanitization

- All input strings validated for length and character set
- Maximum message length: 10,000 tokens per prompt
- Prevent injection attacks via message content

### Resource Management

- Limit concurrent generations
- Timeout generation after 60 seconds (per request)
- Reuse diffusion steps across requests when possible

## Versioning

**Contract Version**: 1.0.0

**Breaking Changes**: Will increment major version (e.g., 2.0.0)

**Backward Compatibility**:
- v1 API is stable; new features extend without breaking
- Reserved fields may be used for future capabilities
- deprecation policy: Minimum 6 months notice before removing fields

## Related Documentation

- [Spec Requirements](../spec.md)
- [Data Model](../data-model.md)
- [Implementation Plan](../plan.md)
- [Quickstart Guide](../quickstart.md)
