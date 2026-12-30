
import sys
import json

from mcp import Client, StdioServerParameters


async def call_mcp_tool(tool_name: str, arguments: dict):

    server_params = StdioServerParameters(
        command=sys.executable,
        args=["-m", "mcp_integration.server"]
    )

    async with Client(server_params) as client:

        result = await client.call_tool(
            tool_name,
            arguments
        )

        if result.is_error:
            raise RuntimeError(
                f"MCP tool failed: {tool_name}"
            )

        for item in result.content:
            if hasattr(item, "text"):
                return json.loads(item.text)

        return {}


async def get_employee_roles(employee_id: str):

    return await call_mcp_tool(
        "get_user_roles_tool",
        {"employee_id": employee_id}
    )


async def check_employee_sod(employee_id: str):

    return await call_mcp_tool(
        "check_sod_conflicts_tool",
        {"employee_id": employee_id}
    )
