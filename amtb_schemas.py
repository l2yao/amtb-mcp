from typing import Optional, List, Any
from pydantic import BaseModel, Field


class Category(BaseModel):
    id: Optional[str] = Field(None, description="Category ID")
    name: Optional[str] = Field(None, description="Category name")
    description: Optional[str] = Field(None, description="Category description")
    icon: Optional[str] = Field(None, description="Icon URL or identifier")
    url: Optional[str] = Field(None, description="Category URL")
    metadata: dict = Field(default_factory=dict, description="Full original metadata")


class SubCategory(BaseModel):
    id: Optional[str] = Field(None, description="Subcategory ID")
    name: Optional[str] = Field(None, description="Subcategory name")
    description: Optional[str] = Field(None, description="Subcategory description")
    icon: Optional[str] = Field(None, description="Icon URL or identifier")
    url: Optional[str] = Field(None, description="Subcategory URL")
    metadata: dict = Field(default_factory=dict, description="Full original metadata")


class AMTBCategoryDetails(BaseModel):
    id: Optional[str] = Field(None, description="Category ID")
    name: Optional[str] = Field(None, description="Category name")
    description: Optional[str] = Field(None, description="Category description")
    icon: Optional[str] = Field(None, description="Icon URL or identifier")
    subcategories: List[SubCategory] = Field(default_factory=list, description="List of subcategories")
    metadata: dict = Field(default_factory=dict, description="Full original metadata")


class AMTBTextResource(BaseModel):
    menu_id: str = Field(..., description="Menu/Category ID")
    number: int = Field(..., description="Resource number (1-based)")
    format_number: str = Field(..., description="Formatted 4-digit number with leading zeros")
    extension: str = Field(..., description="File extension: 'doc' or 'pdf'")
    url: str = Field(..., description="Download URL")
    filename: Optional[str] = Field(None, description="Suggested filename")
    metadata: dict = Field(default_factory=dict, description="Additional metadata")


class DownloadResult(BaseModel):
    status: str = Field(..., description="'success' or 'error'")
    path: Optional[str] = Field(None, description="Local path to downloaded file")
    size: Optional[int] = Field(None, description="Number of bytes written")
    content_type: Optional[str] = Field(None, description="HTTP content-type")
    error: Optional[str] = Field(None, description="Error message on failure")


class GenerationResult(BaseModel):
    status: str = Field(..., description="'success' or 'error'")
    generated_files: List[str] = Field(default_factory=list, description="Paths of generated files")
    error: Optional[str] = Field(None, description="Error message on failure")


class PlaylistEntry(BaseModel):
    title: str
    link: str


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


class AMTBDownloadResourceResponse(BaseModel):
    """Response for downloading AMTB text resources."""
    status: str = Field(..., description="Response status: 'success' or 'error'")
    menu_id: str = Field(..., description="The menu/category ID")
    number: int = Field(..., description="The resource number")
    extension: str = Field(..., description="The file extension")
    resource: Optional[AMTBTextResource] = Field(None, description="The resource information")
    content: Optional[bytes] = Field(None, description="File content (base64 encoded for JSON)")
    download_url: Optional[str] = Field(None, description="The download URL")


class AMTBDownloadResourceErrorResponse(BaseModel):
    """Error response for AMTB resource download."""
    status: str = Field(default="error", description="Response status")
    menu_id: str = Field(..., description="The menu/category ID")
    number: int = Field(..., description="The resource number")
    extension: str = Field(..., description="The file extension")
    error_type: str = Field(..., description="Type of error")
    error_message: str = Field(..., description="Error message details")

class IPTVPlaylistResult(BaseModel):
    status: str = Field(..., description="'success' or 'error'")
    generated_files: List[str] = Field(default_factory=list, description="Paths of generated files")
    error: Optional[str] = Field(None, description="Error message on failure")

class BudaeduDownloadResult(BaseModel):
    status: str = Field(..., description="'success' or 'error'")
    downloaded_files: List[str] = Field(default_factory=list, description="List of files downloaded")
    error: Optional[str] = Field(None, description="Error message on failure")
