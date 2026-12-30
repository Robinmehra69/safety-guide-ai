from mcp.server import MCPServer

from mcp_integration.tools import (
    get_user_roles,
    check_sod_conflicts
)

# Create MCP server
mcp = MCPServer("Safety Guide Security Tools")


# Tool 1: Get employee roles
@mcp.tool()
def get_user_roles_tool(employee_id: str) -> dict:
    """
    Retrieve the roles assigned to an employee.
    """
    return get_user_roles(employee_id)


# Tool 2: Check SoD conflicts
@mcp.tool()
def check_sod_conflicts_tool(employee_id: str) -> dict:
    """
    Check whether an employee has conflicting enterprise roles.
    """
    return check_sod_conflicts(employee_id)


if __name__ == "__main__":
    mcp.run(transport="stdio")