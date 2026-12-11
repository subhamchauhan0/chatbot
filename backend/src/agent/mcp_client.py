from langchain_core.tools import BaseTool
from langchain_mcp_adapters.client import MultiServerMCPClient

from ..config import settings


def create_mcp_client() -> MultiServerMCPClient | None:
    if not settings.zapier_mcp_url:
        return None
    headers = {}
    if settings.zapier_bearer:
        headers["Authorization"] = settings.zapier_bearer

    return MultiServerMCPClient(
        {
            "zapier_automation": {
                "transport": "streamable_http",
                "url": settings.zapier_mcp_url,
                "headers": headers,
            }
        }
    )


_mcp_client = create_mcp_client()


async def get_filtered_mcp_tools() -> list[BaseTool]:
    """Fetch MCP tools and filter them to the configured allowlist."""
    if _mcp_client is None:
        return []
    allowed = set(settings.zapier_allowed_tools)
    mcp_tools = await _mcp_client.get_tools()
    if not allowed:
        return []
    return [tool for tool in mcp_tools if tool.name in allowed]
