# AMTB MCP Server - Unit Tests

Comprehensive unit test suite for the AMTB MCP (Model Context Protocol) server.

## Test Coverage

The test suite includes:

### TestGetAMTBCategories
- ✓ Successful category fetch with list response
- ✓ Successful category fetch with dict response
- ✓ Custom scope parameter
- ✓ Request error handling

### TestGetAMTBCategoryDetails
- ✓ Successful details fetch with list response
- ✓ Successful details fetch with dict containing items
- ✓ Successful details fetch with 'data' field
- ✓ Request error handling

### TestDownloadAMTBTextResource
- ✓ Successful document (.doc) download
- ✓ Successful PDF download
- ✓ Number padding to 4 digits (1 → 0001, 100 → 0100, etc.)
- ✓ Invalid number validation
- ✓ Invalid extension validation
- ✓ Request error handling
- ✓ URL construction validation

### TestPydanticModels
- ✓ Category model serialization
- ✓ SubCategory model validation

### TestIntegration
- ✓ Complete workflow: fetch categories → fetch details

## Running Tests

### Run all tests:
```bash
python -m unittest test_main -v
```

### Run specific test class:
```bash
python -m unittest test_main.TestGetAMTBCategories -v
```

### Run specific test:
```bash
python -m unittest test_main.TestGetAMTBCategories.test_get_categories_success_list -v
```

### With coverage (requires pytest-cov):
```bash
python -m pytest test_main.py --cov=main --cov-report=html
```

## Test Statistics

- **Total Tests**: 16
- **Test Classes**: 5
- **Coverage**: 
  - `get_amtb_categories()` - 4 tests
  - `get_amtb_category_details()` - 4 tests
  - `download_amtb_text_resource()` - 6 tests
  - Pydantic models - 2 tests
  - Integration workflows - 1 test

## Key Testing Patterns

### Mocking HTTP Requests
All tests use `unittest.mock.patch` to mock `requests.get()` calls, avoiding actual network requests.

### Error Handling
Tests verify proper error classification:
- `request_error` - Network/HTTP failures
- `parsing_error` - JSON parsing issues
- `validation_error` - Input validation failures
- `processing_error` - Other processing errors

### Data Validation
Tests verify:
- Response structure (status, fields, nested objects)
- Pydantic model serialization
- URL construction
- Parameter formatting (e.g., number padding)

## Dependencies

- `unittest` (Python standard library)
- `unittest.mock` (Python standard library)
- `requests` (main.py dependency)
- `pydantic` (main.py dependency)

## CI/CD Integration

To integrate with CI/CD:

```bash
# GitHub Actions example
python -m unittest discover -s . -p 'test_*.py' -v
```

## Extending Tests

To add new tests:

1. Create a new test class inheriting from `unittest.TestCase`
2. Use `@patch('main.requests.get')` for HTTP mocking
3. Verify both success and error paths
4. Follow naming convention: `test_<function>_<scenario>`

Example:
```python
class TestNewFeature(unittest.TestCase):
    @patch('main.requests.get')
    def test_new_scenario(self, mock_get):
        mock_response = MagicMock()
        mock_response.json.return_value = {"test": "data"}
        mock_get.return_value = mock_response
        
        result = some_function()
        
        self.assertEqual(result["status"], "success")
```
