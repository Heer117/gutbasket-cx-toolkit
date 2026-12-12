"""FastAPI entrypoint for Gutbasket CX Toolkit (Order Desk + Brew Buddy)."""

from contextlib import asynccontextmanager
from pathlib import Path

from fastapi import FastAPI, HTTPException, Query
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel

from brew_buddy import optimized as brew_buddy_optimized
from order_desk import db

STATIC_DIR = Path(__file__).resolve().parent / "static"


@asynccontextmanager
async def lifespan(app: FastAPI):
    db.init_db()
    yield


app = FastAPI(title="Gutbasket CX Toolkit", lifespan=lifespan)
app.mount("/static", StaticFiles(directory=str(STATIC_DIR)), name="static")


class TicketReplyRequest(BaseModel):
    reply_text: str


class BrewBuddyRequest(BaseModel):
    question: str


@app.get("/")
def serve_index():
    return FileResponse(STATIC_DIR / "index.html")


@app.get("/health")
def health():
    return {"status": "ok"}


@app.get("/api/stats")
def api_stats():
    return db.get_stats()


@app.get("/api/orders/search")
def api_search_orders(q: str = Query("", description="Phone, Order ID, or AWB")):
    return db.search_orders(q)


@app.get("/api/tickets")
def api_list_tickets():
    return {"tickets": db.list_open_tickets()}


@app.post("/api/tickets/{ticket_id}/reply")
def api_reply_ticket(ticket_id: str, body: TicketReplyRequest):
    if not body.reply_text.strip():
        raise HTTPException(status_code=400, detail="Reply text cannot be empty.")
    updated = db.send_ticket_reply(ticket_id, body.reply_text)
    if not updated:
        raise HTTPException(status_code=404, detail="Ticket not found.")
    return {"ticket": updated}


@app.post("/api/brew-buddy/ask")
def api_brew_buddy_ask(body: BrewBuddyRequest):
    q = body.question.strip()
    if not q:
        raise HTTPException(status_code=400, detail="Question cannot be empty.")
    try:
        return brew_buddy_optimized.answer(q)
    except RuntimeError as exc:
        raise HTTPException(status_code=503, detail=str(exc)) from exc
