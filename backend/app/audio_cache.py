"""
音声キャッシュ管理モジュール
"""
import hashlib
import os
from pathlib import Path
from typing import Optional
import logging

logger = logging.getLogger(__name__)


class AudioCache:
    """音声キャッシュ管理クラス"""

    def __init__(self, cache_dir: str = "cache/audio"):
        """
        初期化

        Args:
            cache_dir: キャッシュディレクトリのパス
        """
        self.cache_dir = Path(cache_dir)
        self.cache_dir.mkdir(parents=True, exist_ok=True)
        logger.info(f"AudioCache initialized with cache_dir: {self.cache_dir}")

    def _generate_cache_key(self, text: str, speaker_id: int) -> str:
        """
        キャッシュキーを生成

        Args:
            text: 音声テキスト
            speaker_id: 話者ID

        Returns:
            キャッシュキー（ファイル名）
        """
        # テキストとspeaker_idを組み合わせてハッシュ化
        content = f"{text}_{speaker_id}"
        hash_value = hashlib.sha256(content.encode()).hexdigest()
        return f"{hash_value}.mp3.b64"

    def get(self, text: str, speaker_id: int) -> Optional[str]:
        """
        キャッシュから音声データを取得

        Args:
            text: 音声テキスト
            speaker_id: 話者ID

        Returns:
            Base64エンコードされた音声データ、キャッシュがない場合はNone
        """
        cache_key = self._generate_cache_key(text, speaker_id)
        cache_file = self.cache_dir / cache_key

        if cache_file.exists():
            try:
                with open(cache_file, "r", encoding="utf-8") as f:
                    audio_data = f.read()
                logger.debug(f"Cache hit: {cache_key}")
                return audio_data
            except Exception as e:
                logger.error(f"Failed to read cache file {cache_key}: {e}")
                return None
        else:
            logger.debug(f"Cache miss: {cache_key}")
            return None

    def set(self, text: str, speaker_id: int, audio_data: str) -> None:
        """
        音声データをキャッシュに保存

        Args:
            text: 音声テキスト
            speaker_id: 話者ID
            audio_data: Base64エンコードされた音声データ
        """
        cache_key = self._generate_cache_key(text, speaker_id)
        cache_file = self.cache_dir / cache_key

        try:
            with open(cache_file, "w", encoding="utf-8") as f:
                f.write(audio_data)
            logger.info(f"Cache saved: {cache_key}")
        except Exception as e:
            logger.error(f"Failed to save cache file {cache_key}: {e}")

    def clear(self) -> int:
        """
        すべてのキャッシュをクリア

        Returns:
            削除したファイル数
        """
        count = 0
        for cache_file in self.cache_dir.glob("*.b64"):
            try:
                cache_file.unlink()
                count += 1
            except Exception as e:
                logger.error(f"Failed to delete cache file {cache_file}: {e}")

        logger.info(f"Cleared {count} cache files")
        return count

    def get_cache_stats(self) -> dict:
        """
        キャッシュ統計情報を取得

        Returns:
            統計情報の辞書
        """
        cache_files = list(self.cache_dir.glob("*.b64"))
        total_size = sum(f.stat().st_size for f in cache_files)

        return {
            "cache_dir": str(self.cache_dir),
            "file_count": len(cache_files),
            "total_size_bytes": total_size,
            "total_size_mb": round(total_size / (1024 * 1024), 2)
        }
