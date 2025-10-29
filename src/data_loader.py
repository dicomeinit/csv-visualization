import io
import logging
import pandas as pd
import streamlit as st
import requests

logger = logging.getLogger(__name__)


class DataLoader:

    def __init__(self, encodings=None):
        self.encodings = encodings or ['utf-8', 'cp1251', 'latin-1', 'cp1252']

    @st.cache_data(ttl=3600)
    def load_from_url(_self, url: str) -> pd.DataFrame:
        if 'drive.google.com' in url:
            url = _self._convert_gdrive_url(url)
        try:
            response = requests.get(url, timeout=30)
            response.raise_for_status()

            for encoding in _self.encodings:
                try:
                    df = pd.read_csv(io.StringIO(response.text), encoding=encoding)
                    logger.info(f"Loaded {len(df)} rows with {encoding} encoding")
                    return df
                except UnicodeDecodeError:
                    continue

            raise ValueError("Failed to decode CSV with any supported encoding")

        except Exception as e:
            logger.error(f"Error loading from URL: {e}")
            raise ValueError(f"Failed to load data: {e}")

    @st.cache_data(ttl=3600)
    def load_from_file(_self, file) -> pd.DataFrame:
        for encoding in _self.encodings:
            try:
                file.seek(0)
                df = pd.read_csv(file, encoding=encoding)
                logger.info(f"Loaded {len(df)} rows with {encoding} encoding")
                return df
            except UnicodeDecodeError:
                continue
            except Exception as e:
                logger.warning(f"Failed with {encoding}: {e}")

        raise ValueError("Failed to decode CSV with any supported encoding")

    def load_local_csv(self, path: str) -> pd.DataFrame:
        for encoding in self.encodings:
            try:
                df = pd.read_csv(path, encoding=encoding)
                logger.info(f"Loaded {len(df)} rows from {path}")
                return df
            except UnicodeDecodeError:
                continue

        raise ValueError(f"Failed to load {path}")

    @staticmethod
    def _convert_gdrive_url(url: str) -> str:
        import re

        patterns = [
            r"drive\.google\.com/file/d/([a-zA-Z0-9_-]+)",
            r"[?&]id=([a-zA-Z0-9_-]+)"
        ]

        for pattern in patterns:
            match = re.search(pattern, url)
            if match:
                file_id = match.group(1)
                return f"https://drive.google.com/uc?export=download&id={file_id}"

        return url
