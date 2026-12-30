
import asyncio
import sys

from mcp import Client, StdioServerParameters


async def main():

    # Start our MCP server
    server_params = StdioServerParameters(
        command=sys.executable,
        args=["-m", "mcp_integration.server"]
    )

    # Connect MCP client to MCP server
    async with Client(server_params) as client:

        print("\nConnected to MCP server!")

        # Discover available tools
        tools = await client.list_tools()

        print("\nAvailable MCP tools:")

        for tool in tools.tools:
            print("-", tool.name)

        # Test Tool 1
        print("\nTesting employee roles:")

        result1 = await client.call_tool(
            "get_user_roles_tool",
            {"employee_id": "EMP001"}
        )

        print(result1)

        # Test Tool 2
        print("\nTesting SoD conflicts:")

        result2 = await client.call_tool(
            "check_sod_conflicts_tool",
            {"employee_id": "EMP003"}
        )

        print(result2)


if __name__ == "__main__":
    asyncio.run(main())
