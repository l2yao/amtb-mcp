"""
Simple tool wrapper to fetch AMTB menu and optionally persist per-category JSON files.
This is an initial, lightweight wrapper that uses amtb_utils for HTTP and file helpers.
"""
from __future__ import annotations

import os
import logging
from typing import Dict, Any

import sys
import os
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import amtb_utils as utils

logger = logging.getLogger(__name__)


def fetch_amtb_menu(scope: str = "amtb", write_files: bool = True, out_dir: str = "amtb") -> Dict[str, Any]:
    """Fetch the AMTB menu JSON and optionally write files to out_dir/menu.json and per-category files.

    Returns a dict with status and metadata.
    """
    url = f"https://www.amtb.tw/v2/newcategory?scope={scope}"
    try:
        raw = utils.fetch_json(url)
    except Exception as e:
        logger.exception("Failed to fetch AMTB menu: %s", e)
        return {"status": "error", "error": str(e)}

    menu_path = os.path.join(out_dir, "menu.json")

    if write_files:
        try:
            utils.ensure_dir(out_dir)
            utils.safe_write_json(raw, menu_path)
        except Exception as e:
            logger.exception("Failed to write menu.json: %s", e)
            return {"status": "error", "error": f"write_menu_failed: {e}", "menu": raw}

        # Try to create per-category JSON files similar to the original fetch script
        try:
            for item in raw.get("categories", []):
                for items in item.get("categories", []):
                    dir_name = items.get("AMTB_NAME")
                    if not dir_name:
                        continue
                    pdir = os.path.join(out_dir, dir_name)
                    utils.ensure_dir(pdir)
                    for subitem in items.get("categories", []):
                        name = subitem.get("AMTB_NAME")
                        amtb_id = subitem.get("AMTB_ID")
                        if not name or not amtb_id:
                            continue
                        try:
                            sub_raw = utils.fetch_json(f"https://www.amtb.tw/v2/newcategory/{amtb_id}")
                            utils.safe_write_json(sub_raw, os.path.join(pdir, f"{name}.json"))
                        except Exception as e:
                            logger.warning("Failed fetch/write for subcategory %s: %s", amtb_id, e)
        except Exception as e:
            logger.warning("Error iterating categories: %s", e)

    return {"status": "success", "menu_path": menu_path, "categories": len(raw.get("categories", []))}


if __name__ == "__main__":
    print(fetch_amtb_menu(write_files=False))
