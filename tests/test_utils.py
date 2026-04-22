import unittest
import os
import tempfile
import json
from unittest.mock import patch

import sys
import os
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import amtb_utils
from tools import fetch_tool


class TestUtils(unittest.TestCase):

    def test_safe_write_json_and_read(self):
        with tempfile.TemporaryDirectory() as tmp:
            p = os.path.join(tmp, "menu.json")
            data = {"x": 1}
            amtb_utils.safe_write_json(data, p)
            self.assertTrue(os.path.exists(p))
            with open(p, 'r', encoding='utf-8') as f:
                loaded = json.load(f)
            self.assertEqual(loaded, data)

    @patch('amtb_utils.fetch_json')
    def test_fetch_amtb_menu_dry_run(self, mock_fetch_json):
        sample = {
            "categories": [
                {"categories": [
                    {"AMTB_NAME": "Cat", "categories": [
                        {"AMTB_NAME": "Sub", "AMTB_ID": "123"}
                    ]}
                ]}
            ]
        }
        mock_fetch_json.return_value = sample
        res = fetch_tool.fetch_amtb_menu(write_files=False)
        self.assertEqual(res["status"], "success")
        self.assertIn("menu_path", res)


if __name__ == "__main__":
    unittest.main()
