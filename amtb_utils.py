"""
Shared utilities for amtb-mcp tools.

Provides simple HTTP helpers, safe file writes, and concurrent download helpers used by tool wrappers.
"""
from __future__ import annotations

import os
import json
import logging
import base64
from pathlib import Path
from typing import Any, Dict, List, Tuple
from concurrent.futures import ThreadPoolExecutor, as_completed

import requests
from requests.adapters import HTTPAdapter
from urllib3.util import Retry

logger = logging.getLogger(__name__)
logging.basicConfig(level=logging.INFO)


def _make_session(max_retries: int = 3, backoff_factor: float = 0.3) -> requests.Session:
    s = requests.Session()
    retries = Retry(total=max_retries, backoff_factor=backoff_factor, status_forcelist=[429, 500, 502, 503, 504])
    adapter = HTTPAdapter(max_retries=retries)
    s.mount("https://", adapter)
    s.mount("http://", adapter)
    return s

# shared session with retries
SESSION = _make_session()


def ensure_dir(path: str) -> None:
    """Create directory if it does not exist."""
    if not path:
        return
    Path(path).mkdir(parents=True, exist_ok=True)


def fetch_json(url: str, timeout: int = 10) -> Dict[str, Any]:
    """Fetch JSON from URL using a session with retries.

    Raises requests.RequestException on network errors.
    """
    resp = SESSION.get(url, timeout=timeout)
    resp.raise_for_status()
    return resp.json()


def safe_write_json(obj: Any, path: str, ensure_ascii: bool = False, indent: int = 4) -> str:
    """Write obj as JSON to path, creating parent dirs as needed. Returns the path."""
    parent = os.path.dirname(path) or '.'
    ensure_dir(parent)
    with open(path, 'w', encoding='utf-8') as f:
        json.dump(obj, f, ensure_ascii=ensure_ascii, indent=indent)
    return path


def download_to_path(url: str, dest_path: str, timeout: int = 30, chunk_size: int = 8192, overwrite: bool = False) -> Dict[str, Any]:
    """Stream-download a URL to dest_path. Returns metadata dict."""
    parent = os.path.dirname(dest_path) or '.'
    ensure_dir(parent)
    if os.path.exists(dest_path) and not overwrite:
        logger.info("Skipping download, file exists: %s", dest_path)
        return {"status": "exists", "path": dest_path}

    with SESSION.get(url, timeout=timeout, stream=True) as r:
        r.raise_for_status()
        total = 0
        with open(dest_path, 'wb') as wf:
            for chunk in r.iter_content(chunk_size):
                if chunk:
                    wf.write(chunk)
                    total += len(chunk)
    return {"status": "success", "path": dest_path, "size": total, "content_type": r.headers.get("Content-Type")}


def download_to_bytes(url: str, timeout: int = 30) -> bytes:
    r = SESSION.get(url, timeout=timeout)
    r.raise_for_status()
    return r.content


def bytes_to_base64(data: bytes) -> str:
    return base64.b64encode(data).decode('utf-8')


def download_concurrent(tasks: List[Tuple[str, str]], concurrency: int = 4, timeout: int = 30) -> List[Dict[str, Any]]:
    """Download multiple (url, dest_path) tasks concurrently and return list of result metadata."""
    results: List[Dict[str, Any]] = []
    with ThreadPoolExecutor(max_workers=concurrency) as ex:
        future_to_task = {ex.submit(download_to_path, url, dest, timeout): (url, dest) for url, dest in tasks}
        for fut in as_completed(future_to_task):
            url, dest = future_to_task[fut]
            try:
                r = fut.result()
            except Exception as e:
                r = {"status": "error", "url": url, "dest": dest, "error": str(e)}
            results.append(r)
    return results


__all__ = [
    "fetch_json",
    "safe_write_json",
    "download_to_path",
    "download_to_bytes",
    "download_concurrent",
    "bytes_to_base64",
]
