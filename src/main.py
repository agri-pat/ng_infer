# -*- coding: utf-8 -*-
"""FastAPI entry point for the DiffuMamba text diffusion service.

Defines the FastAPI application, lifecycle events for model initialization and
cleanup, and the HTTP endpoints for chat completions and health checks.
"""

import logging
import time
from fastapi import FastAPI, HTTPException
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
from contextlib import asynccontextmanager

from src.engine import DiffuMambaEngine, GenerationError
from src.schemas import ChatCompletionRequest, ChatCompletionResponse

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(levelname)s - %(message)s",
)
logger = logging.getLogger(__name__)


@asynccontextmanager
async def lifespan(app_instance):
    """Application lifespan manager.

    Initializes the diffusion engine on startup and ensures cleanup on shutdown.
    """
    try:
        await engine.initialize()
        logger.info("DiffuMambaEngine initialized successfully")
    except Exception as e:
        logger.error(f"Engine initialization failed: {e}")
    yield
    engine.cleanup()
    logger.info("Engine cleaned up")


app = FastAPI(lifespan=lifespan)


# Convert validation errors to 400 responses
@app.exception_handler(RequestValidationError)
async def validation_exception_handler(request, exc):
    # Convert errors to JSON‑serialisable format
    errors = exc.errors()
    for err in errors:
        ctx = err.get("ctx")
        if isinstance(ctx, dict):
            for k, v in list(ctx.items()):
                if isinstance(v, Exception):
                    ctx[k] = str(v)
    return JSONResponse(status_code=400, content={"detail": errors})


engine = DiffuMambaEngine()


@app.post("/v1/chat/completions", response_model=ChatCompletionResponse)
async def chat_completions(request: ChatCompletionRequest) -> ChatCompletionResponse:
    """Endpoint for generating a chat completion.

    Parameters
    ----------
    request: ChatCompletionRequest
        The OpenAI‑style request payload.

    Returns
    -------
    ChatCompletionResponse
        The generated response.
    """
    start_time = time.time()
    logger.info(f"Received request: {request}")
    try:
        response = engine.generate(request)
        elapsed = time.time() - start_time
        logger.info(f"Generated response in {elapsed:.3f}s")
        return response
    except GenerationError as ge:
        logger.exception("Generation error")
        raise HTTPException(status_code=500, detail=str(ge))
    except Exception:
        logger.exception("Unexpected error")
        raise HTTPException(status_code=500, detail="Internal server error")


@app.get("/health")
async def health_check() -> dict:
    """Simple health‑check endpoint.

    Returns a JSON payload indicating whether the engine is ready.
    """
    if engine.status == "ready":
        return {"status": "ready"}
    return JSONResponse(status_code=503, content={"status": engine.status})
