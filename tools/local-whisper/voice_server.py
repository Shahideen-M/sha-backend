"""Local Faster-Whisper HTTP server for Sha.

Run with the AI-Video virtual environment:
    D:\\Downloads\\Downloads\\AI-Video\\.venv\\Scripts\\python.exe voice_server.py
"""

from __future__ import annotations

import os
import shutil
import subprocess
import tempfile
from pathlib import Path

import numpy as np
import uvicorn
from fastapi import FastAPI, File, Form, HTTPException, UploadFile
from faster_whisper import WhisperModel

MODEL_NAME = os.getenv("WHISPER_MODEL", "Systran/faster-whisper-small.en")
HOST = os.getenv("WHISPER_HOST", "127.0.0.1")
PORT = int(os.getenv("WHISPER_PORT", "8000"))
FFMPEG_PATH = os.getenv("FFMPEG_PATH", "ffmpeg")

ALLOWED_SUFFIXES = {".webm", ".wav", ".mp3", ".m4a", ".mp4", ".ogg", ".oga", ".flac"}

app = FastAPI(title="Sha Local Faster-Whisper")

print(f"Loading model: {MODEL_NAME}", flush=True)
whisper = WhisperModel(
    MODEL_NAME,
    device="cpu",
    compute_type="int8",
    local_files_only=True,
)
print("Model ready.", flush=True)


def decode_audio(path: Path) -> np.ndarray:
    command = [
        FFMPEG_PATH,
        "-v",
        "error",
        "-i",
        str(path),
        "-ar",
        "16000",
        "-ac",
        "1",
        "-f",
        "f32le",
        "pipe:1",
    ]
    result = subprocess.run(command, capture_output=True, check=False)

    if result.returncode != 0:
        detail = result.stderr.decode("utf-8", "ignore").strip()
        raise HTTPException(
            status_code=400,
            detail=f"Could not decode audio: {detail[-300:] or 'ffmpeg failed'}",
        )

    if not result.stdout:
        raise HTTPException(status_code=400, detail="Audio file contains no sound.")

    return np.frombuffer(result.stdout, dtype=np.float32).copy()


@app.get("/health")
def health() -> dict[str, str]:
    return {"status": "ok", "model": MODEL_NAME}


@app.post("/v1/audio/transcriptions")
def transcribe(
    file: UploadFile = File(...),
    model: str = Form(default=MODEL_NAME),
    language: str | None = Form(default=None),
    response_format: str = Form(default="json"),
) -> dict[str, str]:
    # `model` and `response_format` are accepted for OpenAI API compatibility.
    _ = (model, response_format)

    suffix = Path(file.filename or "").suffix.lower()
    if suffix not in ALLOWED_SUFFIXES:
        suffix = ".webm"

    temp_path: Path | None = None

    try:
        with tempfile.NamedTemporaryFile(delete=False, suffix=suffix) as temp:
            temp_path = Path(temp.name)
            shutil.copyfileobj(file.file, temp)

        if temp_path.stat().st_size == 0:
            raise HTTPException(status_code=400, detail="Audio file is empty.")

        selected_language = (language or "").strip() or None
        audio = decode_audio(temp_path)
        segments, _ = whisper.transcribe(
            audio,
            language=selected_language,
            beam_size=5,
            vad_filter=False,
        )
        text = "".join(segment.text for segment in segments).strip()
        return {"text": text}
    except HTTPException:
        raise
    except Exception as error:
        raise HTTPException(
            status_code=500,
            detail=f"Transcription failed: {error}",
        ) from error
    finally:
        if temp_path is not None:
            temp_path.unlink(missing_ok=True)
        file.file.close()


if __name__ == "__main__":
    uvicorn.run(app, host=HOST, port=PORT)
