from fastmcp import FastMCP
from mcp_tools.hr_tools import get_leave_balance, apply_leave, list_upcoming_holidays, list_policies, get_wfh_balance, can_apply_leave, list_all_employees, get_employee_details
from typing import Optional
import ollama
import json
import re
import os
from fastmcp.prompts.prompt import Prompt

# Initialize FastMCP server with authentication
# The authentication logic will likely need to be handled differently,
# for instance, by configuring the FastMCP server with an authentication middleware
# or by directly checking authentication within each tool function if necessary.
mcp = FastMCP("HRManagementServer", dependencies=["ollama"])

# Authentication check (example using an environment variable token)
# This function will need to be called explicitly within each tool or
# integrated into a FastMCP middleware/request handler if available.
def authenticate(request):
    expected_token = os.getenv("X_AUTH_TOKEN", "default_token")
    auth_header = request.get("headers", {}).get("Authorization")
    return auth_header == f"Bearer {expected_token}"

# Tool to route queries to the appropriate HR tool
def route_query(query: str, email: str, start_date: Optional[str] = None, end_date: Optional[str] = None) -> str:
    system_prompt = """
    You are a tool router for an HR management system.
    Decide which tool to call and arguments based on the query.

    Respond ONLY as raw JSON (no code fences, no markdown):
    {"tool": "<tool_name>", "args": {"arg1": "value1"}}

    Tools:
    - list_all_employees()
    - get_leave_balance(email)
    - apply_leave(email, start_date, end_date)
    - list_upcoming_holidays()
    - list_policies()
    - get_wfh_balance()
    - can_apply_leave(email)
    - get_employee_details(email)
    """
    response = ollama.chat(model="gemma3:1b", messages=[
        {"role": "system", "content": system_prompt},
        {"role": "user", "content": query}
    ])
    raw_output = response["message"]["content"].strip()
    raw_output = re.sub(r"^```json|```$", "", raw_output, flags=re.MULTILINE).strip()

    try:
        decision = json.loads(raw_output)
        tool_name = decision.get("tool")
        args = decision.get("args", {})

        TOOLS = {
            "list_all_employees": list_all_employees,
            "get_leave_balance": get_leave_balance,
            "apply_leave": apply_leave,
            "list_upcoming_holidays": list_upcoming_holidays,
            "list_policies": list_policies,
            "get_wfh_balance": get_wfh_balance,
            "can_apply_leave": can_apply_leave,
            "get_employee_details": get_employee_details
        }

        if tool_name not in TOOLS:
            return f"Unknown tool selected: {tool_name}"

        return str(TOOLS[tool_name].invoke(args))
    except json.JSONDecodeError:
        return f"Model output not valid JSON: {raw_output}"
    except Exception as e:
        return f"Error executing tool: {str(e)}"

# Define MCP tools (authentication handled separately)
@mcp.tool
def check_leave_balance(email: str) -> str:
    """Check the leave balance for an employee"""
    # You would typically call authenticate(request) here or have it handled by middleware
    query = f"Get leave balance for {email}"
    return route_query(query, email)

@mcp.tool
def apply_for_leave(email: str, start_date: str, end_date: str) -> str:
    """Apply for leave for an employee"""
    # You would typically call authenticate(request) here or have it handled by middleware
    query = f"Apply leave for {email} from {start_date} to {end_date}"
    return route_query(query, email, start_date, end_date)

@mcp.tool
def list_holidays() -> str:
    """List upcoming holidays"""
    # You would typically call authenticate(request) here or have it handled by middleware
    query = "List upcoming holidays"
    return route_query(query, "")

@mcp.tool
def list_hr_policies() -> str:
    """List HR policies"""
    # You would typically call authenticate(request) here or have it handled by middleware
    query = "List policies"
    return route_query(query, "")

@mcp.tool
def check_wfh_balance(email: str) -> str:
    """Check the wfh balance for an employee"""
    # You would typically call authenticate(request) here or have it handled by middleware
    query = "Get wfh balance of employee " + email
    return route_query(query, "")

@mcp.tool
def can_employee_apply_leave(email: str) -> str:
    """Check if an employee can apply for a leave"""
    # You would typically call authenticate(request) here or have it handled by middleware
    query = f"Can {email} apply for leave?"
    return route_query(query, email)

@mcp.tool
def list_employees() -> str:
    """List all employees"""
    # You would typically call authenticate(request) here or have it handled by middleware
    query = "List all employees"
    return route_query(query, "")

@mcp.tool
def fetch_employee_details(email: str) -> str:
    """List employee details using their email"""
    # You would typically call authenticate(request) here or have it handled by middleware
    query = "List employee details for " + email
    return route_query(query, "")

# define mcp prompts 
class SimplePrompt(Prompt):
    async def render(self, *args, **kwargs):
        return [] 
    
prompts = {
    "check_leave_balance": "Check the leave balance of bob@example.com.",
    "apply_for_leave": "apply leave for bob@example.com from 2023-10-01 to 2023-10-05",
    "list_holidays": "List all upcoming holidays.",
    "list_hr_policies": "List all policies.",
    "check_wfh_balance": "What is bob@example.com work from home balance?",
    "can_employee_apply_leave": "can bob@example.com can apply for leave.",
    "list_employees": "List all employees.",
    "get_employee_details": "details of employee bob@example.com"
}

# Register each prompt (assuming 'mcp' is defined elsewhere)
for name, description in prompts.items():
   prompt = SimplePrompt(name=name, description=description)
   mcp._prompt_manager.add_prompt(prompt)

# Run the server (assuming 'mcp' is defined elsewhere)
if __name__ == "__main__":
   mcp.run(transport="stdio") 
    


# from fastmcp import FastMCP
# from fastmcp.prompts.prompt import PromptMessage

# # Initialize the FastMCP server
# mcp = FastMCP("HR Management Server")

# @mcp.prompt()
# def check_leave_balance() -> list[PromptMessage]:
#     return [PromptMessage(role="user", content="Check the leave balance for an employee.")]

# @mcp.prompt()
# def apply_for_leave() -> list[PromptMessage]:
#     return [PromptMessage(role="user", content="Apply leave for an employee.")]

# @mcp.prompt()
# def list_holidays() -> list[PromptMessage]:
#     return [PromptMessage(role="user", content="List upcoming holidays.")]

# @mcp.prompt()
# def list_hr_policies() -> list[PromptMessage]:
#     return [PromptMessage(role="user", content="List HR policies.")]

# @mcp.prompt()
# def check_wfh_balance() -> list[PromptMessage]:
#     return [PromptMessage(role="user", content="Check work-from-home balance.")]

# @mcp.prompt()
# def can_employee_apply_leave() -> list[PromptMessage]:
#     return [PromptMessage(role="user", content="Check if an employee can apply for leave.")]

# @mcp.prompt()
# def list_employees() -> list[PromptMessage]:
#     return [PromptMessage(role="user", content="List all employees.")]

# @mcp.prompt()
# def get_employee_details() -> list[PromptMessage]:
#     return [PromptMessage(role="user", content="Get details of an employee.")]
