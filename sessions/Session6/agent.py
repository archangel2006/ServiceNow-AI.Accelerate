import json
import time
from pathlib import Path
from typing import Annotated, TypedDict

from dotenv import load_dotenv
load_dotenv()

from langchain_anthropic import ChatAnthropic
from langchain_core.messages import AIMessage, HumanMessage, SystemMessage, ToolMessage
from langchain_core.tools import tool
from langgraph.graph import END, StateGraph
from langgraph.graph.message import add_messages


class AgentState(TypedDict):
    messages: Annotated[list, add_messages]
    iterations: int


model = ChatAnthropic(model="claude-sonnet-4-6", temperature=0)
print("model initialized:", model.model)

DATA_DIR = Path(__file__).resolve().parent

with open(DATA_DIR / "employees.json") as f:
    EMPLOYEES = {e["id"]: e for e in json.load(f)}

with open(DATA_DIR / "balances.json") as f:
    BALANCES = {}
    for row in json.load(f):
        BALANCES.setdefault(row["employee_id"], {})[row["leave_type"]] = row["remaining_days"]

with open(DATA_DIR / "requests.json") as f:
    REQUESTS = json.load(f)

print(f"Loaded {len(EMPLOYEES)} employees, "
      f"{sum(len(v) for v in BALANCES.values())} balance rows, "
      f"{len(REQUESTS)} requests")


@tool
def check_pto_balance(employee_id: str, leave_type: str = "") -> str:
    """Check an employee's PTO balance.

    Args:
        employee_id: Employee ID, e.g. 'E001'.
        leave_type: Optional. One of: annual, sick, earned, casual_sick.
            Leave blank to return every leave type the employee has.
    """
    emp = EMPLOYEES.get(employee_id)
    if emp is None:
        return f"No employee found with ID {employee_id}."

    bal = BALANCES.get(employee_id, {})
    if leave_type:
        days = bal.get(leave_type)
        if days is None:
            return f"{emp['full_name']} has no '{leave_type}' leave type on file."
        return f"{emp['full_name']} has {days} {leave_type} day(s) remaining."

    if not bal:
        return f"{emp['full_name']} has no leave balances on file."
    parts = ", ".join(f"{v} {k}" for k, v in bal.items())
    return f"{emp['full_name']} has {parts} remaining."


@tool
def list_leave_requests(employee_id: str, status: str = "") -> str:
    """List leave requests submitted by an employee.

    Args:
        employee_id: Employee ID, e.g. 'E001'.
        status: Optional filter -- one of: approved, pending, rejected.
    """
    emp = EMPLOYEES.get(employee_id)
    if emp is None:
        return f"No employee found with ID {employee_id}."

    reqs = [r for r in REQUESTS if r["employee_id"] == employee_id]
    if status:
        reqs = [r for r in reqs if r["status"] == status]

    if not reqs:
        qualifier = f" {status}" if status else ""
        return f"{emp['full_name']} has no{qualifier} leave requests on file."

    lines = [
        f"{r['id']}: {r['leave_type']} leave, {r['start_date']} to {r['end_date']} ({r['status']})"
        for r in reqs
    ]
    return "; ".join(lines)


TOOLS = [check_pto_balance, list_leave_requests]
TOOLS_BY_NAME = {t.name: t for t in TOOLS}
model_with_tools = model.bind_tools(TOOLS)

SYSTEM_PROMPT = (
    "You are TimeOffBot, a friendly PTO assistant. Use check_pto_balance for "
    "balance questions and list_leave_requests for questions about pending, "
    "approved, or upcoming leave. Keep replies to 1-2 sentences."
)