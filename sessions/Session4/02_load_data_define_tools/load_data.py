import json
from pathlib import Path

#DATA = Path(".")   # change if your JSONs live elsewhere

DATA = Path(__file__).parent

with open(DATA / "employees.json") as f:
    EMPLOYEES = {e["id"]: e for e in json.load(f)}

with open(DATA / "balances.json") as f:
    _b = json.load(f)
    BALANCES = {}
    for row in _b:
        BALANCES.setdefault(row["employee_id"], {})[row["leave_type"]] = row["remaining_days"]

with open(DATA / "requests.json") as f:
    REQUESTS = json.load(f)


# --- Real tool functions ---
def get_pto_balance(employee_id, leave_type=None):
    """Look up balances for an employee. If leave_type is given, return just that."""
    if employee_id not in EMPLOYEES:
        return {"error": f"Unknown employee {employee_id}"}
    emp = EMPLOYEES[employee_id]
    bal = BALANCES.get(employee_id, {})
    if leave_type:
        return {
            "employee_id": employee_id, "name": emp["full_name"], "country": emp["country"],
            "leave_type": leave_type, "remaining_days": bal.get(leave_type),
        }
    return {
        "employee_id": employee_id, "name": emp["full_name"], "country": emp["country"],
        "balances": bal,
    }

def list_leave_requests(employee_id, status=None):
    """Return leave requests for an employee, optionally filtered by status."""
    reqs = [r for r in REQUESTS if r["employee_id"] == employee_id]
    if status:
        reqs = [r for r in reqs if r["status"] == status]
    return {"employee_id": employee_id, "count": len(reqs), "requests": reqs}