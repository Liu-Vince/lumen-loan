import asyncio
import json
import logging
from contextlib import asynccontextmanager

from dotenv import load_dotenv
load_dotenv()

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import StreamingResponse
from pydantic import BaseModel

import agent

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger("lumenloan")


app = FastAPI(title="LumenLoan Backend")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)


class ChatRequest(BaseModel):
    message: str
    session_id: str = "demo"


class ActionRequest(BaseModel):
    name: str
    surfaceId: str = ""
    sourceComponentId: str = ""
    timestamp: str = ""
    context: dict = {}


@app.post("/api/chat")
async def chat(req: ChatRequest):
    logger.info(f"[chat] message={req.message!r}")

    async def stream():
        async for a2ui_msg in agent.run(req.message, req.session_id):
            logger.info(f"[SSE] {a2ui_msg[:120]}")
            yield f"data: {a2ui_msg}\n\n"
            await asyncio.sleep(0)

    return StreamingResponse(
        stream(),
        media_type="text/event-stream",
        headers={"Cache-Control": "no-cache", "X-Accel-Buffering": "no"},
    )


@app.post("/api/action")
async def action(req: ActionRequest):
    logger.info(f"[action] name={req.name!r} context={req.context}")

    async def stream():
        async for a2ui_msg in agent.handle_action(req.name, req.context):
            logger.info(f"[SSE] {a2ui_msg[:120]}")
            yield f"data: {a2ui_msg}\n\n"
            await asyncio.sleep(0)

    return StreamingResponse(
        stream(),
        media_type="text/event-stream",
        headers={"Cache-Control": "no-cache", "X-Accel-Buffering": "no"},
    )


@app.get("/health")
async def health():
    return {"status": "ok"}
