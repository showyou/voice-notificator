"""
POST /speak エンドポイント
テキストを受け取り、VOICEVOXで音声生成してブラウザにブロードキャスト
"""
from fastapi import APIRouter, HTTPException
from pydantic import BaseModel
from typing import Optional
import logging
from app.voicevox import VoicevoxClient
from app.websocket import manager

router = APIRouter()
logger = logging.getLogger(__name__)

voicevox_client = VoicevoxClient(use_cache=True)


class SpeakRequest(BaseModel):
    text: str
    speaker_id: Optional[int] = 1
    speed_scale: Optional[float] = 1.0
    pitch_scale: Optional[float] = 0.05
    intonation_scale: Optional[float] = 1.0


@router.post("/speak")
async def speak(req: SpeakRequest):
    """
    テキストをVOICEVOXで音声合成し、接続中の全ブラウザに配信する
    """
    if not req.text.strip():
        raise HTTPException(status_code=400, detail="text is required")

    logger.info(f"Speak request: text={req.text[:50]!r}, speaker={req.speaker_id}")

    audio_base64 = await voicevox_client.generate_audio(
        text=req.text,
        speaker=req.speaker_id,
        speed_scale=req.speed_scale,
        pitch_scale=req.pitch_scale,
        intonation_scale=req.intonation_scale,
    )

    if audio_base64 is None:
        raise HTTPException(status_code=502, detail="VOICEVOX audio generation failed")

    await manager.broadcast({
        "type": "audio_response",
        "audio": audio_base64,
        "text": req.text,
    })

    connected = len(manager.active_connections)
    logger.info(f"Broadcasted to {connected} client(s)")

    return {"status": "ok", "text": req.text, "connected_clients": connected}
