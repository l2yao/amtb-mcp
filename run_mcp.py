"""
Entrypoint script to run the MCP server.
Creates a callable `main()` so packaging scripts can point to it.
"""
from main import mcp


def main():
    mcp.run(transport='stdio')


if __name__ == "__main__":
    main()
