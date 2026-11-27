"""
Deck Builder Server — serves the template gallery, static files, and selection API.

Start:   uv run uvicorn server.server:app --host 127.0.0.1 --port 8765
Purpose: Agent opens the gallery, user clicks to select a template, agent polls the API.
No MCP dependency — pure HTTP.
"""

import asyncio
import logging
from pathlib import Path

from fastapi import FastAPI
from fastapi.responses import JSONResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

SKILL_DIR = Path(__file__).resolve().parent.parent

app = FastAPI(title="Deck Builder Server", version="0.1.0")

# ── In-memory selection state ──────────────────────────────────
state: dict = {"slug": None, "confirmed": False}
event: asyncio.Event = asyncio.Event()


class SelectRequest(BaseModel):
    slug: str


@app.get("/api/health")
async def health():
    return {"status": "ok"}


@app.get("/api/selection")
async def get_selection():
    return dict(state)


@app.post("/api/select")
async def select(req: SelectRequest):
    state["slug"] = req.slug
    state["confirmed"] = False
    event.clear()
    logger.info(f"Selected: {req.slug}")
    return {"status": "ok"}


@app.post("/api/confirm")
async def confirm():
    if state["slug"]:
        state["confirmed"] = True
        event.set()
        logger.info(f"Confirmed: {state['slug']}")
        return {"status": "ok", "slug": state["slug"]}
    return JSONResponse({"status": "error", "detail": "No template selected"}, status_code=400)


@app.post("/api/reset")
async def reset():
    state["slug"] = None
    state["confirmed"] = False
    event.clear()
    logger.info("Reset")
    return {"status": "ok"}


@app.get("/api/wait")
async def wait_for_selection(timeout: int = 300):
    """Block until the user confirms a selection, or timeout.

    The agent calls this with curl --max-time to wait for user action.
    """
    try:
        await asyncio.wait_for(event.wait(), timeout=timeout)
        return {"slug": state["slug"], "confirmed": True}
    except asyncio.TimeoutError:
        return {"slug": None, "confirmed": False, "timeout": True}


# ── Static files — MUST be last so /api/* routes take precedence ──
app.mount("/", StaticFiles(directory=str(SKILL_DIR), html=True), name="static")
