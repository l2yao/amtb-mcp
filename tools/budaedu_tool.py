"""Tool for downloading Budaedu resources."""
import os
import requests
import logging
from pathlib import Path
from bs4 import BeautifulSoup
from concurrent.futures import ThreadPoolExecutor
from amtb_schemas import BudaeduDownloadResult

logger = logging.getLogger(__name__)

DOC_TYPES = {'.doc', '.pdf', '.txt', '.zip', '.epub'}
BASE_URL = 'http://ftp.budaedu.org/publish/'

def is_file(link: str) -> bool:
    return Path(link).suffix.lower() in DOC_TYPES

def is_dir(link: str) -> bool:
    return len(link) > 1 and link.endswith('/')

def download_file(url: str, base_dir: str) -> str:
    # Remove protocol and base URL to get a safe relative path
    relative_path = url.replace(BASE_URL, '').replace('http://', '').replace('https://', '')
    dest_path = os.path.join(base_dir, relative_path)
    os.makedirs(os.path.dirname(dest_path), exist_ok=True)
    
    if os.path.exists(dest_path):
        return f"exists:{dest_path}"
    
    r = requests.get(url, timeout=30)
    r.raise_for_status()
    with open(dest_path, 'wb') as f:
        f.write(r.content)
    return dest_path

def download_budaedu_resource(target_url: str = BASE_URL, output_dir: str = "budaedu") -> dict:
    """Download Budaedu resources from a target URL."""
    try:
        downloaded = []
        # Basic crawl logic - simplified to avoid infinite loops or massive scale issues
        # without explicit user approval.
        # For a robust refactor, this could be more sophisticated.
        
        # Simple implementation
        html_text = requests.get(target_url, timeout=30).text
        soup = BeautifulSoup(html_text, 'html.parser')
        
        for link in soup.find_all('a'):
            href = link.get('href')
            if not href:
                continue
            
            full_url = os.path.join(target_url, href)
            if is_file(href):
                path = download_file(full_url, output_dir)
                downloaded.append(path)
        
        return BudaeduDownloadResult(status="success", downloaded_files=downloaded).model_dump()
    except Exception as e:
        logger.exception("Error downloading Budaedu resource: %s", e)
        return BudaeduDownloadResult(status="error", error=str(e)).model_dump()
