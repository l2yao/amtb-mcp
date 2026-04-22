import unittest
import os
import json
import tempfile
from unittest.mock import patch, MagicMock
from tools.iptv_tool import generate_iptv_playlist

class TestIPTVTool(unittest.TestCase):
    def test_generate_iptv_playlist_success(self):
        with tempfile.TemporaryDirectory() as tmp:
            menu_path = os.path.join(tmp, "menu.json")
            template_path = os.path.join(tmp, "template.m3u")
            output_dir = os.path.join(tmp, "output")
            
            # Setup mock data
            with open(template_path, 'w', encoding='utf-8') as f:
                f.write("{% for class in classes %}{{ class.title }}{% endfor %}")
                
            menu_data = {
                "categories": [{"categories": [{"AMTB_NAME": "test_cat"}]}]
            }
            with open(menu_path, 'w', encoding='utf-8') as f:
                json.dump(menu_data, f)
                
            # Create subcategory dir
            cat_dir = os.path.join(tmp, "test_cat")
            os.makedirs(cat_dir)
            with open(os.path.join(cat_dir, "test_file.json"), 'w', encoding='utf-8') as f:
                json.dump({"sutables": {"data": [{"menuid": "123", "numbers": 1, "title": "Test Course"}]}}, f)
                
            result = generate_iptv_playlist(menu_path, template_path, output_dir)
            
            self.assertEqual(result["status"], "success")
            self.assertTrue(len(result["generated_files"]) > 0)

if __name__ == "__main__":
    unittest.main()
