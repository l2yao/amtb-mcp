"""
Unit tests for AMTB MCP server main.py
"""
import unittest
from unittest.mock import patch, MagicMock
import base64
import sys
import os
import requests

# Add parent directory to path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import sys
import os
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from main import (
    get_amtb_categories,
    get_amtb_category_details,
    download_amtb_text_resource,
)
from amtb_schemas import Category, SubCategory


class TestGetAMTBCategories(unittest.TestCase):
    """Tests for get_amtb_categories function"""
    
    @patch('tools.categories_tool.requests.get')
    def test_get_categories_success_list(self, mock_get):
        """Test successful category fetch with list response"""
        mock_response = MagicMock()
        mock_response.json.return_value = [
            {"id": "1", "name": "Category 1", "description": "Desc 1"},
            {"id": "2", "name": "Category 2", "description": "Desc 2"},
        ]
        mock_get.return_value = mock_response
        
        result = get_amtb_categories()
        
        self.assertEqual(result["status"], "success")
        self.assertEqual(result["scope"], "amtb")
        self.assertEqual(result["total_count"], 2)
        self.assertEqual(len(result["categories"]), 2)
        self.assertEqual(result["categories"][0]["id"], "1")
        self.assertEqual(result["categories"][0]["name"], "Category 1")
    
    @patch('tools.categories_tool.requests.get')
    def test_get_categories_custom_scope(self, mock_get):
        """Test with custom scope parameter"""
        mock_response = MagicMock()
        mock_response.json.return_value = []
        mock_get.return_value = mock_response
        
        result = get_amtb_categories(scope="custom")
        
        self.assertEqual(result["scope"], "custom")
        mock_get.assert_called_once_with(
            'https://www.amtb.tw/v2/newcategory?scope=custom'
        )
    
    @patch('tools.categories_tool.requests.get')
    def test_get_categories_request_error(self, mock_get):
        """Test handling of request errors"""
        mock_get.side_effect = requests.exceptions.RequestException("Network error")
        
        result = get_amtb_categories()
        
        self.assertEqual(result["status"], "error")
        self.assertEqual(result["error_type"], "request_error")
        self.assertIn("Network error", result["error_message"])
        self.assertEqual(result["total_count"], 0)


class TestGetAMTBCategoryDetails(unittest.TestCase):
    """Tests for get_amtb_category_details function"""
    
    @patch('tools.category_details_tool.requests.get')
    def test_get_details_success_list(self, mock_get):
        """Test successful category details fetch with list response"""
        mock_response = MagicMock()
        mock_response.json.return_value = [
            {"id": "sub1", "name": "Subcategory 1"},
            {"id": "sub2", "name": "Subcategory 2"},
        ]
        mock_get.return_value = mock_response
        
        result = get_amtb_category_details("48")
        
        self.assertEqual(result["status"], "success")
        self.assertEqual(result["amtb_id"], "48")
        self.assertEqual(result["category"]["id"], "48")
        self.assertEqual(len(result["category"]["subcategories"]), 2)
    
    @patch('tools.category_details_tool.requests.get')
    def test_get_details_success_dict_with_items(self, mock_get):
        """Test successful category details fetch with dict containing items"""
        mock_response = MagicMock()
        mock_response.json.return_value = {
            "id": "48",
            "name": "Category 48",
            "description": "Test category",
            "items": [
                {"id": "sub1", "name": "Item 1"},
                {"id": "sub2", "name": "Item 2"},
            ]
        }
        mock_get.return_value = mock_response
        
        result = get_amtb_category_details("48")
        
        self.assertEqual(result["status"], "success")
        self.assertEqual(result["category"]["name"], "Category 48")
        self.assertEqual(len(result["category"]["subcategories"]), 2)
    
    @patch('tools.category_details_tool.requests.get')
    def test_get_details_request_error(self, mock_get):
        """Test handling of request errors"""
        mock_get.side_effect = requests.exceptions.RequestException("Connection timeout")
        
        result = get_amtb_category_details("48")
        
        self.assertEqual(result["status"], "error")
        self.assertEqual(result["error_type"], "request_error")
        self.assertIn("Connection timeout", result["error_message"])


class TestDownloadAMTBTextResource(unittest.TestCase):
    """Tests for download_amtb_text_resource function"""
    
    @patch('tools.categories_tool.requests.get')
    def test_download_success_doc(self, mock_get):
        """Test successful document download"""
        file_content = b"Test document content"
        mock_response = MagicMock()
        mock_response.content = file_content
        mock_response.headers = {"content-type": "application/msword"}
        mock_get.return_value = mock_response
        
        result = download_amtb_text_resource("48", 1, "doc")
        
        self.assertEqual(result["status"], "success")
        self.assertEqual(result["menu_id"], "48")
        self.assertEqual(result["number"], 1)
        self.assertEqual(result["extension"], "doc")
        self.assertIn("download_url", result)
        self.assertIn("content", result)
        self.assertEqual(result["resource"]["format_number"], "0001")
        self.assertEqual(result["resource"]["filename"], "48-0001.doc")
        
        # Verify URL construction
        self.assertIn("sn=48-0001", result["download_url"])
        self.assertIn("docstype=doc", result["download_url"])
        
        # Verify content is base64 encoded
        decoded_content = base64.b64decode(result["content"])
        self.assertEqual(decoded_content, file_content)
    
    @patch('tools.categories_tool.requests.get')
    def test_download_success_pdf(self, mock_get):
        """Test successful PDF download"""
        file_content = b"PDF content"
        mock_response = MagicMock()
        mock_response.content = file_content
        mock_response.headers = {"content-type": "application/pdf"}
        mock_get.return_value = mock_response
        
        result = download_amtb_text_resource("48", 5, "pdf")
        
        self.assertEqual(result["status"], "success")
        self.assertEqual(result["extension"], "pdf")
        self.assertEqual(result["resource"]["format_number"], "0005")
        self.assertIn("docstype=pdf", result["download_url"])
    
    def test_download_number_padding(self):
        """Test that numbers are properly padded to 4 digits"""
        with patch('tools.download_tool.requests.get') as mock_get:
            mock_response = MagicMock()
            mock_response.content = b"test"
            mock_response.headers = {}
            mock_get.return_value = mock_response
            
            test_cases = [
                (1, "0001"),
                (10, "0010"),
                (100, "0100"),
                (1000, "1000"),
                (9999, "9999"),
            ]
            
            for number, expected_format in test_cases:
                result = download_amtb_text_resource("48", number, "doc")
                self.assertEqual(result["resource"]["format_number"], expected_format)
    
    def test_download_invalid_number(self):
        """Test validation of number parameter"""
        result = download_amtb_text_resource("48", 0, "doc")
        self.assertEqual(result["status"], "error")
        self.assertEqual(result["error_type"], "validation_error")
        self.assertIn("positive integer", result["error_message"])
        
        result = download_amtb_text_resource("48", -1, "doc")
        self.assertEqual(result["status"], "error")
    
    def test_download_invalid_extension(self):
        """Test validation of extension parameter"""
        result = download_amtb_text_resource("48", 1, "txt")
        self.assertEqual(result["status"], "error")
        self.assertEqual(result["error_type"], "validation_error")
        self.assertIn("Extension must be", result["error_message"])
        
        result = download_amtb_text_resource("48", 1, "docx")
        self.assertEqual(result["status"], "error")
    
    @patch('tools.categories_tool.requests.get')
    def test_download_request_error(self, mock_get):
        """Test handling of request errors"""
        mock_get.side_effect = requests.exceptions.RequestException("Download failed")
        
        result = download_amtb_text_resource("48", 1, "doc")
        
        self.assertEqual(result["status"], "error")
        self.assertEqual(result["error_type"], "request_error")
        self.assertIn("Download failed", result["error_message"])
        self.assertEqual(result["menu_id"], "48")
        self.assertEqual(result["number"], 1)
    
    @patch('tools.categories_tool.requests.get')
    def test_download_url_construction(self, mock_get):
        """Test correct URL construction"""
        mock_response = MagicMock()
        mock_response.content = b"test"
        mock_response.headers = {}
        mock_get.return_value = mock_response
        
        download_amtb_text_resource("abc123", 7, "pdf")
        
        mock_get.assert_called_once()
        called_url = mock_get.call_args[0][0]
        self.assertIn("https://ft.amtb.cn/ft.php", called_url)
        self.assertIn("sn=abc123-0007", called_url)
        self.assertIn("docstype=pdf", called_url)


class TestPydanticModels(unittest.TestCase):
    """Tests for Pydantic model validation and serialization"""
    
    def test_category_model(self):
        """Test Category model"""
        category = Category(
            id="1",
            name="Test Category",
            description="Test description",
            icon="icon.png",
            url="http://example.com"
        )
        self.assertEqual(category.id, "1")
        self.assertEqual(category.name, "Test Category")
        
        data = category.model_dump()
        self.assertIsInstance(data, dict)
        self.assertEqual(data["id"], "1")
    
    def test_subcategory_model(self):
        """Test SubCategory model"""
        subcategory = SubCategory(
            id="sub1",
            name="Subcategory",
            metadata={"custom": "data"}
        )
        self.assertEqual(subcategory.id, "sub1")
        self.assertEqual(subcategory.metadata["custom"], "data")


class TestIntegration(unittest.TestCase):
    """Integration tests combining multiple functions"""
    
    @patch('tools.categories_tool.requests.get')
    def test_workflow_categories_to_details(self, mock_get):
        """Test workflow: get categories, then get details"""
        mock_response_1 = MagicMock()
        mock_response_1.json.return_value = [
            {"id": "48", "name": "Category 48"}
        ]
        
        mock_response_2 = MagicMock()
        mock_response_2.json.return_value = [
            {"id": "sub1", "name": "Sub 1"}
        ]
        
        mock_get.side_effect = [mock_response_1, mock_response_2]
        
        cat_result = get_amtb_categories()
        self.assertEqual(cat_result["status"], "success")
        self.assertGreater(len(cat_result["categories"]), 0)
        
        cat_id = cat_result["categories"][0]["id"]
        
        detail_result = get_amtb_category_details(cat_id)
        self.assertEqual(detail_result["status"], "success")
        self.assertEqual(detail_result["amtb_id"], cat_id)


if __name__ == "__main__":
    unittest.main(verbosity=2)
