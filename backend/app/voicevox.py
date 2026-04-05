"""
VOICEVOX API クライアント
"""
import httpx
import os
import base64
import logging
import io
from typing import Optional
from pydub import AudioSegment
from app.audio_cache import AudioCache

logger = logging.getLogger(__name__)


class VoicevoxClient:
    """VOICEVOX API クライアント"""

    # MP3変換設定
    MP3_BITRATE = "64k"  # ビットレート（音声なので64kbpsで十分）

    def __init__(self, use_cache: bool = True):
        self.base_url = os.getenv("VOICEVOX_API_URL", "http://voicevox:50021")
        self.use_cache = use_cache
        self.audio_cache = AudioCache() if use_cache else None
        # コネクションプールを持つ共有クライアント
        transport = httpx.AsyncHTTPTransport(
            retries=3,
            limits=httpx.Limits(
                max_connections=20,
                max_keepalive_connections=10,
            ),
        )
        self._client = httpx.AsyncClient(
            timeout=httpx.Timeout(timeout=120.0, connect=10.0),
            transport=transport,
        )
        logger.info(
            f"VoicevoxClient initialized with base_url: {self.base_url}, "
            f"cache: {'enabled' if use_cache else 'disabled'}"
        )

    async def close(self):
        """HTTPクライアントをクローズする"""
        await self._client.aclose()

    def _convert_wav_to_mp3(self, wav_bytes: bytes) -> bytes:
        """
        WAVをMP3に変換

        Args:
            wav_bytes: WAV形式の音声データ

        Returns:
            MP3形式の音声データ
        """
        # WAVを読み込み
        audio = AudioSegment.from_wav(io.BytesIO(wav_bytes))

        # MP3に変換
        mp3_buffer = io.BytesIO()
        audio.export(mp3_buffer, format="mp3", bitrate=self.MP3_BITRATE)
        mp3_buffer.seek(0)

        return mp3_buffer.read()

    # デフォルトのピッチスケール（少し高め）
    DEFAULT_PITCH_SCALE = 0.05

    async def generate_audio(
        self,
        text: str,
        speaker: int = 1,
        speed_scale: float = 1.0,
        pitch_scale: float = DEFAULT_PITCH_SCALE,
        intonation_scale: float = 1.0
    ) -> Optional[str]:
        """
        テキストから音声を生成

        Args:
            text: 読み上げテキスト
            speaker: 話者ID
            speed_scale: 話速（0.5～2.0）
            pitch_scale: 音高（-0.15～0.15）
            intonation_scale: 抑揚（0.0～2.0）

        Returns:
            Base64エンコードされた音声データ（WAV形式）
        """
        # キャッシュチェック（デフォルトパラメータの場合のみ）
        if self.use_cache and speed_scale == 1.0 and pitch_scale == self.DEFAULT_PITCH_SCALE and intonation_scale == 1.0:
            cached_audio = self.audio_cache.get(text, speaker)
            if cached_audio:
                logger.info(f"Using cached audio for text: {text[:50]}...")
                return cached_audio

        try:
            # 音声合成用のクエリを作成
            logger.info(f"Creating audio query for text: {text}")
            query_response = await self._client.post(
                f"{self.base_url}/audio_query",
                params={
                    "text": text,
                    "speaker": speaker
                }
            )
            query_response.raise_for_status()
            query_data = query_response.json()

            # パラメータ調整
            query_data["speedScale"] = speed_scale
            query_data["pitchScale"] = pitch_scale
            query_data["intonationScale"] = intonation_scale

            # 音声合成
            logger.info(f"Synthesizing audio with speaker: {speaker}")
            synthesis_response = await self._client.post(
                f"{self.base_url}/synthesis",
                params={"speaker": speaker},
                json=query_data
            )
            synthesis_response.raise_for_status()

            # WAVからMP3に変換
            wav_bytes = synthesis_response.content
            mp3_bytes = self._convert_wav_to_mp3(wav_bytes)

            # MP3をBase64エンコード
            audio_base64 = base64.b64encode(mp3_bytes).decode('utf-8')

            logger.info(
                f"Audio generated successfully, WAV: {len(wav_bytes)} bytes -> "
                f"MP3: {len(mp3_bytes)} bytes (compression: {len(mp3_bytes)/len(wav_bytes)*100:.1f}%)"
            )

            # キャッシュに保存（デフォルトパラメータの場合のみ）
            if self.use_cache and speed_scale == 1.0 and pitch_scale == self.DEFAULT_PITCH_SCALE and intonation_scale == 1.0:
                self.audio_cache.set(text, speaker, audio_base64)

            return audio_base64

        except httpx.HTTPError as e:
            logger.error(f"VOICEVOX API error: {str(e)}", exc_info=True)
            return None
        except Exception as e:
            logger.error(f"Unexpected error in generate_audio: {str(e)}", exc_info=True)
            return None

    async def get_speakers(self) -> Optional[list]:
        """
        利用可能な話者一覧を取得

        Returns:
            話者情報のリスト
        """
        try:
            response = await self._client.get(f"{self.base_url}/speakers")
            response.raise_for_status()
            return response.json()

        except httpx.HTTPError as e:
            logger.error(f"Failed to get speakers: {str(e)}", exc_info=True)
            return None

    async def health_check(self) -> bool:
        """
        VOICEVOX APIのヘルスチェック

        Returns:
            APIが利用可能な場合True
        """
        try:
            response = await self._client.get(f"{self.base_url}/speakers")
            return response.status_code == 200

        except Exception as e:
            logger.error(f"VOICEVOX health check failed: {str(e)}")
            return False
