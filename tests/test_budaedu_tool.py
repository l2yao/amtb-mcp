import unittest
import os
import tempfile
from unittest.mock import patch, MagicMock
from tools.budaedu_tool import download_budaedu_resource

class TestBudaeduTool(unittest.TestCase):
    @patch('tools.budaedu_tool.requests.get')
    def test_download_budaedu_success(self, mock_get):
        # Mock HTML response
        mock_html = MagicMock()
        mock_html.text = '<html><a href="test.pdf">PDF</a></html>'
        
        # Mock file download response
        mock_file = MagicMock()
        mock_file.content = b"fake pdf content"
        
        mock_get.side_effect = [mock_html, mock_file]
        
        with tempfile.TemporaryDirectory() as tmp:
            result = download_budaedu_resource(target_url="http://fake.url/", output_dir=tmp)
            
            self.assertEqual(result["status"], "success")

if __name__ == "__main__":
    unittest.main()
