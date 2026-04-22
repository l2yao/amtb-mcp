"""AMTB MCP Server - Minimal orchestration module.

This module serves as the entry point for the AMTB MCP server. It coordinates
tool registration by importing and delegating to individual tool modules.

Architecture:
- amtb_schemas.py: Centralized Pydantic models for all tools
- *_tool.py: Individual tool implementations
- main.py: MCP registration and coordination

Tool modules:
- categories_tool: get_amtb_categories()
- category_details_tool: get_amtb_category_details()
- download_tool: download_amtb_text_resource()
- fetch_tool: fetch_amtb_menu()
"""

from mcp.server.fastmcp import FastMCP

mcp = FastMCP("AMTB")


@mcp.tool()
def get_amtb_categories(scope: str = "amtb") -> dict:
    """Fetch and return structured category data from AMTB.
    
    Fetches categories from https://www.amtb.tw/v2/newcategory?scope=amtb
    and returns a structured output with category details.
    
    Args:
        scope: Category scope (default: "amtb")
    
    Returns:
        Dictionary with status, categories list, and metadata.
    """
    from tools.categories_tool import get_amtb_categories as _get_amtb_categories
    return _get_amtb_categories(scope)


@mcp.tool()
def get_amtb_category_details(amtb_id: str) -> dict:
    """Fetch detailed information for a specific AMTB category.
    
    Fetches category details from https://www.amtb.tw/v2/newcategory/{amtb_id}
    The amtb_id can be obtained from the get_amtb_categories() tool output.
    
    Args:
        amtb_id: The category ID to fetch details for
    
    Returns:
        Dictionary with status, category details, and subcategories.
    """
    from tools.category_details_tool import get_amtb_category_details as _get_amtb_category_details
    return _get_amtb_category_details(amtb_id)


@mcp.tool()
def download_amtb_text_resource(menu_id: str, number: int, extension: str = "doc") -> dict:
    """Download a text resource from AMTB.
    
    Downloads resources from https://ft.amtb.cn/ft.php?sn={menu_id}-{number}&docstype={ext}
    The menu_id and number_range can be obtained from get_amtb_category_details() output.
    
    Args:
        menu_id: The menu/category ID (found in AMTBCategoryDetailsResponse)
        number: The resource number (1-based integer)
        extension: File extension - 'doc' or 'pdf' (default: 'doc')
    
    Returns:
        Dictionary with status, resource metadata, download_url, and base64-encoded content.
    """
    from tools.download_tool import download_amtb_text_resource as _download_amtb_text_resource
    return _download_amtb_text_resource(menu_id, number, extension)


@mcp.tool()
def fetch_amtb_menu(scope: str = "amtb", write_files: bool = True, out_dir: str = "amtb") -> dict:
    """Fetch the AMTB menu JSON and optionally write files to out_dir/menu.json and per-category files.
    
    Args:
        scope: Category scope (default: "amtb")
        write_files: Whether to write the menu and category JSONs to disk.
        out_dir: Directory to save the output files.
    
    Returns:
        Dictionary with status and metadata.
    """
    from tools.fetch_tool import fetch_amtb_menu as _fetch_amtb_menu
    return _fetch_amtb_menu(scope, write_files, out_dir)


@mcp.tool()
def generate_iptv_playlist(menu_path: str, template_path: str, output_dir: str = "output") -> dict:
    """Generate IPTV playlist files."""
    from tools.iptv_tool import generate_iptv_playlist as _generate_iptv_playlist
    return _generate_iptv_playlist(menu_path, template_path, output_dir)


@mcp.tool()
def download_budaedu_resource(target_url: str = "http://ftp.budaedu.org/publish/", output_dir: str = "budaedu") -> dict:
    """Download Budaedu resources from a target URL."""
    from tools.budaedu_tool import download_budaedu_resource as _download_budaedu_resource
    return _download_budaedu_resource(target_url, output_dir)


if __name__ == "__main__":
    mcp.run(transport='stdio')
