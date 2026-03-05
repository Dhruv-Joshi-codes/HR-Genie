from langgraph.graph import StateGraph, END
from langchain_core.runnables import RunnableLambda
from mcp_tools.hr_tools import (
    get_leave_balance,
    apply_leave,
    list_upcoming_holidays,
    list_policies,
    get_wfh_balance,
    can_apply_leave,
    list_all_employees,
    get_employee_details,
    add_holiday,
    add_employee,
    add_policy,
    update_employee
)
import operator
from typing import TypedDict, Annotated, List, Optional 
import operator
from langchain_core.messages import BaseMessage
import re
import ollama 
import json


# Define the state schema (must be passed to StateGraph
class AgentState(TypedDict):
    input: str
    query: str
    email: str
    start_date: Optional[str]
    end_date: Optional[str]
    category: str
    description: str
    chat_history: Annotated[List[BaseMessage], operator.add]
    agent_outcome: Optional[BaseMessage]
    intermediate_steps: Annotated[List[BaseMessage], operator.add]
    result: str  # to store final result


# Register all tools in one dictionary
TOOLS = {
    "list_all_employees": list_all_employees,
    "get_leave_balance": get_leave_balance,
    "apply_leave": apply_leave,
    "list_upcoming_holidays": list_upcoming_holidays,
    "list_policies": list_policies,
    "get_wfh_balance": get_wfh_balance,
    "can_apply_leave": can_apply_leave,
    "get_employee_details": get_employee_details,
    "add_holiday": add_holiday,
    "add_employee": add_employee,
    "add_policy": add_policy,
    "update_employee": update_employee
}


def node_handler(state: AgentState):
    query = state["query"]

    system_prompt = """
    You are a tool router for an HR management system.
    Decide which tool to call and arguments based on the *query*.
    respond only if the query is related to any of the tools otherwise throw an error saying" i am hr chatbot".
    Respond ONLY as raw JSON (no code fences, no markdown):
    {"tool": "<tool_name>", "args": {"arg1": "value1"}}

    tools
    - list_all_employees()
    - get_leave_balance(email)
    - apply_leave(email, start_date, end_date)
    - list_upcoming_holidays()
    - list_policies()
    - get_wfh_balance(email)
    - can_apply_leave(email)
    - get_employee_details(email)
    - add_holiday(name, date_str)
    - add_employee(name, email, leave_balance, package, department, position)
    - add_policy(title, content)

    
    sample queries 
        "What is leave balance of (email)" : "get_leave_balance",
        "apply leave for (email) from (start_date) to (end_date)" : "apply_leave",
        "What are the upcoming holidays?" : "list_upcoming_holidays",
        "What are the company policies?" : "list_policies",
        "what is work from home or wfh balance of (email)" : "get_wfh_balance",
        "can (email) apply for leave?" : "can_apply_leave",
        "list all employees" : "list_all_employees",
        "details of (email)" : "get_employee_details",
        "list all employees in engineering department" : "list_all_employees",
        "list all employees earning more than 10 LPA" : "list_all_employees"
        "add holiday of (name) on (date_str)": "add_holiday",
        "add employee (name) with email (email), leave balance (leave_balance), package (package), department (department), position (position)": "add_employee",
        "add policy (title) with content (content)": "add_policy"
        "update employee (email) with name (name), leave balance (leave_balance), package (package), department (department), position (position)": "update_employee"
    

    """

    response = ollama.chat(model="gemma3:1b", messages=[
        {"role": "system", "content": system_prompt},
        {"role": "user", "content": query}
    ])

    raw_output = response["message"]["content"].strip()

    # Remove ```json fences if present
    raw_output = re.sub(r"^```json|```$", "", raw_output, flags=re.MULTILINE).strip()

    try:
        decision = json.loads(raw_output)
        print(f"Model decision: {decision}")  # Debugging line
        tool_name = decision.get("tool")
        args = decision.get("args", {})

        if tool_name not in TOOLS:
            return {"result": f"Unknown tool selected by model: {tool_name}"}
        if len(query.strip()) < 10:
            return {"result": "Query too short. Please be more specific."}

        result = TOOLS[tool_name].invoke(args)
        return {"result": result}

    except json.JSONDecodeError:
        return {"result": f"Model output not valid JSON after cleaning: {raw_output}"}
    except Exception as e:
        return {"result": f"Error executing tool: {str(e)}"}

# Build the graph
def build_graph():
    graph = StateGraph(AgentState)  # Pass schema here
    graph.add_node("process_query", RunnableLambda(node_handler))
    graph.add_edge("process_query", END)
    graph.set_entry_point("process_query")
    return graph.compile()

# Node handler 1

# def node_handler(state: AgentState):
#     query = state["query"].lower()
#     if "balance" in query:
#         return {"result": get_leave_balance.invoke({"email": state["email"]})}
#     elif "apply" in query:
#         return {"result": apply_leave.invoke({
#             "email": state["email"],
#             "start_date": state["start_date"],
#             "end_date": state["end_date"]
#         })}
#     elif "holiday" in query:
#         return {"result": list_upcoming_holidays.invoke({})}
#     elif "policy" in query:
#         return {"result": list_policies.invoke({})}
#     elif "wfh" in query or "work from home" in query:
#         return {"result": get_wfh_balance.invoke({"email": state["email"]})}
#     elif "add holiday" in query:
#         return {"result": add_holiday.invoke({})}
    
#     return {"result": "I didn't understand the request."}


# def normalize_date(date_str: str) -> str:
#     """Converts dates like 2025/07/23 or 2025-07-23 to 2025-07-23 (ISO)."""
#     for fmt in ("%Y/%m/%d", "%Y-%m-%d"):
#         try:
#             return datetime.strptime(date_str, fmt).strftime("%Y-%m-%d")
#         except ValueError:
#             continue
#     return date_str  # return as-is if format not matched


# def parse_query(query: str) -> dict:
#     query = query.lower()

#     email_match = re.search(r"[\w\.-]+@[\w\.-]+", query)
#     raw_dates = re.findall(r"\d{4}[-/]\d{2}[-/]\d{2}", query)
#     dates = [normalize_date(d) for d in raw_dates]

#     # Extract department if present
#     dept_match = re.search(r"in\s+([a-z\s]+?)\s*(?:earning|$)", query)
#     department = dept_match.group(1).strip() if dept_match else None

#     # Extract package filter (e.g., "earning more than 10 LPA")
#     pkg_match = re.search(r"earning\s+(?:more than|over)\s+(\d+)\s*lpa", query)
#     min_package = float(pkg_match.group(1)) if pkg_match else None

#     # Detect holiday name for "add holiday"
#     holiday_name_match = None
#     if "add" in query and "holiday" in query:
#         match = re.search(r"holiday\s+([a-z\s]+?)(?:\s+on|$)", query)
#         if match:
#             holiday_name_match = match.group(1).strip()

#     # Intent priority
#     if "wfh" in query or "work from home" in query:
#         intent = "wfh"
#     elif "holiday" in query:
#         intent = "holiday"
#     elif "apply" in query:
#         intent = "apply_leave"
#     elif "all employees" in query or "show employees" in query:
#         intent = "employee_list_all"
#     elif "balance" in query:
#         intent = "balance"
#     elif "policy" in query:
#         intent = "policy"
#     else:
#         intent = "unknown"

#     return {
#         "intent": intent,
#         "email": email_match.group() if email_match else None,
#         "start_date": dates[0] if len(dates) > 0 else None,
#         "end_date": dates[1] if len(dates) > 1 else None,
#         "holiday_name": holiday_name_match,
#         "department": department,
#         "min_package": min_package
#     }


# def node_handler(state: AgentState):
#     parsed = parse_query(state["query"])
#     query_text = state["query"].lower()

#     # Special case for "can apply leave"
#     if "can" in query_text and "apply" in query_text:
#         return {"result": can_apply_leave.invoke({"email": parsed["email"]})}

#     # Intent-based routing
#     if parsed["intent"] == "balance":
#         return {"result": get_leave_balance.invoke({"email": parsed["email"]})}

#     elif parsed["intent"] == "apply_leave":
#         return {"result": apply_leave.invoke({
#             "email": parsed["email"],
#             "start_date": parsed["start_date"],
#             "end_date": parsed["end_date"]
#         })}

#     elif parsed["intent"] == "holiday":
#         if parsed["holiday_name"] and parsed["start_date"]:
#             return {"result": add_holiday.invoke({
#                 "name": parsed["holiday_name"],
#                 "holiday_date": parsed["start_date"]
#             })}
#         return {"result": list_upcoming_holidays.invoke({})}

#     elif parsed["intent"] == "policy":
#         return {"result": list_policies.invoke({})}

#     elif parsed["intent"] == "wfh":
#         return {"result": get_wfh_balance.invoke({"email": parsed["email"]})}

#     if parsed["intent"] == "employee_list_all":
#         return {"result": list_all_employees.invoke({})}

#     return {"result": "I couldn't understand your query."}


