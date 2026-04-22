"""Tool for generating IPTV playlists."""
import os
import json
import logging
from pathlib import Path
from jinja2 import Template
from amtb_schemas import IPTVPlaylistResult

logger = logging.getLogger(__name__)

def generate_link(course: dict, index: int) -> str:
    menuid = course.get('menuid', '')
    menuidparent = course.get('menuidparent', '')
    mediatype = 'mp3' if course.get('mp4') == '0' else 'mp4'
    return f"https://vod.amtb.de/vod/_definst_/{mediatype}/{menuidparent}/{menuid}/{menuid}-{str(index).zfill(4)}.{mediatype}/playlist.m3u8"

def generate_iptv_playlist(menu_path: str, template_path: str, output_dir: str = "output") -> dict:
    """Generate IPTV playlist files."""
    try:
        if not os.path.exists(template_path):
            return IPTVPlaylistResult(status="error", error=f"Template not found: {template_path}").model_dump()

        with open(template_path, 'r', encoding='utf-8') as f:
            playlist_template = Template(f.read())
        
        with open(menu_path, 'r', encoding='utf-8') as f:
            menus = json.load(f)

        generated_files = []
        
        # This assumes menu.json format matches the structure in the original script
        for categories in menus.get('categories', []):
            for category in categories.get('categories', []):
                # The original script assumes a specific dir structure based on menu.json
                # This needs to be adapted if file paths are not exactly as expected.
                # For now, keeping the logic as close as possible.
                category_name = category.get('AMTB_NAME')
                if not category_name:
                    continue
                    
                # Note: The original script looked in ../amtb/Name
                # Adjust pathing as necessary for the new MCP server context
                dir_path = os.path.join(os.path.dirname(menu_path), category_name)
                if not os.path.exists(dir_path):
                    continue

                for file in os.listdir(dir_path):
                    if not file.endswith('.json'):
                        continue
                        
                    file_path = os.path.join(dir_path, file)
                    with open(file_path, 'r', encoding='utf-8') as f:
                        json_f = json.load(f)
                        for course in json_f.get('sutables', {}).get('data', []):
                            classes = []
                            for index in range(course.get('numbers', 0)):
                                classes.append({
                                    'title': f"{course.get('title', '')}{index+1}",
                                    'link': generate_link(course, index+1)
                                })
                            
                            playlist_file = playlist_template.render(classes=classes)
                            out_file = os.path.join(output_dir, category_name, Path(file).stem, f"{course.get('menuid')}.m3u")
                            os.makedirs(os.path.dirname(out_file), exist_ok=True)
                            with open(out_file, 'w', encoding='utf-8') as wf:
                                wf.write(playlist_file)
                            generated_files.append(out_file)

        return IPTVPlaylistResult(status="success", generated_files=generated_files).model_dump()
    except Exception as e:
        logger.exception("Error generating IPTV playlist: %s", e)
        return IPTVPlaylistResult(status="error", error=str(e)).model_dump()
