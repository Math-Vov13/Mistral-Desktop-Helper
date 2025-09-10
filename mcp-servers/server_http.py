from fastmcp import FastMCP

server = FastMCP("MCP Desktop HTTP", include_tags=["http"], instructions="Provides HTTP request capabilities. Use with caution.")


@server.tool(tags=["http"])
async def fetch_url(url: str) -> str:
    """Fetch the content of a URL and return its text."""
    try:
        import httpx
        async with httpx.AsyncClient() as client:
            response = await client.get(url)
            response.raise_for_status()
            return response.text
    except Exception as e:
        return f"Error fetching URL: {e}"


if __name__ == "__main__":
    server.run(transport="stdio")