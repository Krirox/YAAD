"""One screen. The practice index answers even when Prisma and Timbre are disconnected."""

from __future__ import annotations

from pathlib import Path

from fastapi import FastAPI, File, Form, HTTPException, UploadFile
from fastapi.responses import FileResponse, Response
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel

from yaad.answer import speakable
from yaad.gnani import GnaniError, GnaniNotConfigured, configured, synthesize, transcribe
from yaad.records import RECORDS
from yaad.search import search_memory

ROOT = Path(__file__).resolve().parent.parent
STATIC = ROOT / "static"

app = FastAPI(title="Yaad", docs_url=None, redoc_url=None)
app.mount("/static", StaticFiles(directory=STATIC), name="static")


class SearchBody(BaseModel):
    transcript: str
    language: str = "hi-en"


class SpeakBody(BaseModel):
    text: str
    language: str = "hi-en"


def _public(result: dict, language: str) -> dict:
    shown = []
    for row in result.get("shown", []):
        shown.append(
            {
                "id": row["id"],
                "person": row["person"],
                "place": row["place"],
                "state": row["state"],
                "kind": row["kind"],
                "amount_inr": row["amount_inr"],
                "year": row["year"],
                "reasons": row["reasons"],
                "winner": row["id"] == result.get("winner_id"),
            }
        )
    return {
        "engine": result["engine"],
        "status": result["status"],
        "spoken_amount_inr": result["spoken_amount_inr"],
        "winner_id": result["winner_id"],
        "question": result["question"],
        "shown": shown,
        "speech": speakable(result, language),
        "banner": "Practice index. Real problem. Yaad does not collect money.",
    }


@app.get("/")
def index() -> FileResponse:
    return FileResponse(STATIC / "index.html")


@app.get("/api/health")
def health() -> dict:
    return {
        "records": len(RECORDS),
        "search": "local",
        "evon": "not-loaded",
        "prisma": "ready" if configured() else "missing-key",
        "timbre": "ready" if configured() else "missing-key",
    }


@app.post("/api/search")
def search(body: SearchBody) -> dict:
    transcript = body.transcript.strip()
    if not transcript:
        raise HTTPException(status_code=400, detail="Say what you remember.")
    return {"transcript": transcript, **_public(search_memory(transcript), body.language)}


@app.post("/api/listen")
async def listen(
    audio_file: UploadFile = File(...),
    language: str = Form("hi-en"),
) -> dict:
    audio = await audio_file.read()
    if not audio:
        raise HTTPException(status_code=400, detail="The recording was empty.")
    try:
        heard = transcribe(audio, audio_file.filename or "memory.wav", language)
    except GnaniNotConfigured as exc:
        raise HTTPException(status_code=503, detail=str(exc)) from exc
    except GnaniError as exc:
        raise HTTPException(status_code=502, detail=str(exc)) from exc
    transcript = heard["transcript"].strip()
    return {
        "transcript": transcript,
        "prisma_request_id": heard.get("request_id"),
        **_public(search_memory(transcript), language),
    }


@app.post("/api/speak")
def speak(body: SpeakBody) -> Response:
    text = body.text.strip()
    if not text:
        raise HTTPException(status_code=400, detail="There is nothing to speak.")
    try:
        wav = synthesize(text, body.language)
    except GnaniNotConfigured as exc:
        raise HTTPException(status_code=503, detail=str(exc)) from exc
    except GnaniError as exc:
        raise HTTPException(status_code=502, detail=str(exc)) from exc
    return Response(content=wav, media_type="audio/wav")
