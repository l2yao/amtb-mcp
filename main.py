from mcp.server.fastmcp import FastMCP
import requests
from typing import Optional, List, Any
from pydantic import BaseModel, Field

mcp = FastMCP("AMTB")


class Category(BaseModel):
    """Represents a single category from AMTB."""
    id: Optional[str] = Field(None, description="Category ID")
    name: Optional[str] = Field(None, description="Category name")
    description: Optional[str] = Field(None, description="Category description")
    icon: Optional[str] = Field(None, description="Icon URL or identifier")
    url: Optional[str] = Field(None, description="Category URL")
    metadata: dict = Field(default_factory=dict, description="Full original metadata")


class SubCategory(BaseModel):
    """Represents a subcategory item within a detailed category."""
    id: Optional[str] = Field(None, description="Subcategory ID")
    name: Optional[str] = Field(None, description="Subcategory name")
    description: Optional[str] = Field(None, description="Subcategory description")
    icon: Optional[str] = Field(None, description="Icon URL or identifier")
    url: Optional[str] = Field(None, description="Subcategory URL")
    metadata: dict = Field(default_factory=dict, description="Full original metadata")


class AMTBCategoryDetails(BaseModel):
    """Detailed information for a specific AMTB category."""
    id: Optional[str] = Field(None, description="Category ID")
    name: Optional[str] = Field(None, description="Category name")
    description: Optional[str] = Field(None, description="Category description")
    icon: Optional[str] = Field(None, description="Icon URL or identifier")
    subcategories: List[SubCategory] = Field(default_factory=list, description="List of subcategories")
    metadata: dict = Field(default_factory=dict, description="Full original metadata")


class AMTBCategoryDetailsResponse(BaseModel):
    """Structured response for detailed category info."""
    status: str = Field(..., description="Response status: 'success' or 'error'")
    amtb_id: str = Field(..., description="The requested category ID")
    category: Optional[AMTBCategoryDetails] = Field(None, description="Detailed category information")
    raw_data: Optional[Any] = Field(None, description="Complete unprocessed JSON response")


class AMTBCategoryDetailsErrorResponse(BaseModel):
    """Error response for detailed category info."""
    status: str = Field(default="error", description="Response status")
    amtb_id: str = Field(..., description="The requested category ID")
    error_type: str = Field(..., description="Type of error: 'request_error' or 'parsing_error'")
    error_message: str = Field(..., description="Error message details")
    category: Optional[AMTBCategoryDetails] = Field(None, description="None on error")


class AMTBCategoriesResponse(BaseModel):
    """Structured response for AMTB categories endpoint."""
    status: str = Field(..., description="Response status: 'success' or 'error'")
    scope: str = Field(default="amtb", description="The requested scope")
    categories: List[Category] = Field(default_factory=list, description="List of categories")
    total_count: int = Field(default=0, description="Total number of categories")
    raw_data: Optional[Any] = Field(None, description="Complete unprocessed JSON response")


class AMTBCategoriesErrorResponse(BaseModel):
    """Error response for AMTB categories endpoint."""
    status: str = Field(default="error", description="Response status")
    scope: str = Field(default="amtb", description="The requested scope")
    error_type: str = Field(..., description="Type of error: 'request_error' or 'parsing_error'")
    error_message: str = Field(..., description="Error message details")
    categories: List[Category] = Field(default_factory=list, description="Empty list on error")
    total_count: int = Field(default=0, description="Always 0 on error")


@mcp.tool()
def get_amtb_categories(scope: str = "amtb") -> dict:
    """Fetch and return structured category data from AMTB.
    
    Fetches categories from https://www.amtb.tw/v2/newcategory?scope=amtb
    and returns a structured output with category details.
    
    Args:
        scope: Category scope (default: "amtb")
    
    Returns:
        A Pydantic-validated dictionary containing:
        - categories: List of Category objects with id, name, and metadata
        - total_count: Total number of categories
        - scope: The requested scope
        - status: "success" or "error"
    """
    try:
        response = requests.get(f'https://www.amtb.tw/v2/newcategory?scope={scope}')
        response.raise_for_status()
        raw_data = response.json()
        
        # Parse categories from raw data
        categories = []
        if isinstance(raw_data, list):
            for item in raw_data:
                category = Category(
                    id=item.get("id"),
                    name=item.get("name"),
                    description=item.get("description"),
                    icon=item.get("icon"),
                    url=item.get("url"),
                    metadata=item
                )
                categories.append(category)
        elif isinstance(raw_data, dict):
            # If response is a dict, wrap it
            category = Category(metadata=raw_data)
            categories.append(category)
        
        # Build response using Pydantic model
        response_obj = AMTBCategoriesResponse(
            status="success",
            scope=scope,
            categories=categories,
            total_count=len(categories),
            raw_data=raw_data
        )
        return response_obj.model_dump()
        
    except requests.exceptions.RequestException as e:
        error_response = AMTBCategoriesErrorResponse(
            status="error",
            scope=scope,
            error_type="request_error",
            error_message=str(e)
        )
        return error_response.model_dump()
    except Exception as e:
        error_response = AMTBCategoriesErrorResponse(
            status="error",
            scope=scope,
            error_type="parsing_error",
            error_message=str(e)
        )
        return error_response.model_dump()

@mcp.tool()
def get_amtb_category_details(amtb_id: str) -> dict:
    """Fetch detailed information for a specific AMTB category.
    
    Fetches category details from https://www.amtb.tw/v2/newcategory/{amtb_id}
    The amtb_id can be obtained from the get_amtb_categories() tool output.
    
    Args:
        amtb_id: The category ID to fetch details for
    
    Returns:
        A Pydantic-validated dictionary containing:
        - status: "success" or "error"
        - amtb_id: The requested category ID
        - category: Detailed category information with subcategories
        - raw_data: Complete unprocessed JSON response
    """
    try:
        response = requests.get(f'https://www.amtb.tw/v2/newcategory/{amtb_id}')
        response.raise_for_status()
        raw_data = response.json()
        
        # Parse subcategories from raw data
        subcategories = []
        if isinstance(raw_data, list):
            for item in raw_data:
                subcategory = SubCategory(
                    id=item.get("id"),
                    name=item.get("name"),
                    description=item.get("description"),
                    icon=item.get("icon"),
                    url=item.get("url"),
                    metadata=item
                )
                subcategories.append(subcategory)
            # If response is a list, create a category wrapper
            category_details = AMTBCategoryDetails(
                id=amtb_id,
                subcategories=subcategories,
                metadata={"items": raw_data}
            )
        elif isinstance(raw_data, dict):
            # If response is a dict, extract category info and subcategories
            category_details = AMTBCategoryDetails(
                id=raw_data.get("id", amtb_id),
                name=raw_data.get("name"),
                description=raw_data.get("description"),
                icon=raw_data.get("icon"),
                metadata=raw_data
            )
            # Check if dict contains items/subcategories
            items = raw_data.get("items") or raw_data.get("data") or []
            if items and isinstance(items, list):
                for item in items:
                    subcategory = SubCategory(
                        id=item.get("id"),
                        name=item.get("name"),
                        description=item.get("description"),
                        icon=item.get("icon"),
                        url=item.get("url"),
                        metadata=item
                    )
                    subcategories.append(subcategory)
                category_details.subcategories = subcategories
        else:
            # Fallback for other types
            category_details = AMTBCategoryDetails(
                id=amtb_id,
                metadata={"raw": str(raw_data)}
            )
        
        # Build response using Pydantic model
        response_obj = AMTBCategoryDetailsResponse(
            status="success",
            amtb_id=amtb_id,
            category=category_details,
            raw_data=raw_data
        )
        return response_obj.model_dump()
        
    except requests.exceptions.RequestException as e:
        error_response = AMTBCategoryDetailsErrorResponse(
            status="error",
            amtb_id=amtb_id,
            error_type="request_error",
            error_message=str(e)
        )
        return error_response.model_dump()
    except Exception as e:
        error_response = AMTBCategoryDetailsErrorResponse(
            status="error",
            amtb_id=amtb_id,
            error_type="parsing_error",
            error_message=str(e)
        )
        return error_response.model_dump()

if __name__ == "__main__":
    #mcp.run(transport='stdio')
    print(get_amtb_category_details("48"))
    #print(get_amtb_categories())
