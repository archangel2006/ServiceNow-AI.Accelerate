from load_data import get_pto_balance, list_leave_requests

# --- Tool schemas the model will see ---
tools = [
    {
        "name": "get_pto_balance",
        "description": (
            "Get an employee's remaining leave balance. "
            "Use this when the user asks how much PTO, vacation, annual, sick, earned, or "
            "casual leave an employee has left. Leave types vary by country: 'annual' and "
            "'sick' for US/DE/UK; 'earned' and 'casual_sick' for IN. "
            "Omit leave_type to return all balances for the employee."
        ),
        "input_schema": {
            "type": "object",
            "properties": {
                "employee_id": {"type": "string", "description": "Employee ID, e.g. 'E001'."},
                "leave_type": {
                    "type": "string",
                    "description": "Optional. One of: annual, sick, earned, casual_sick.",
                    "enum": ["annual", "sick", "earned", "casual_sick"]
                }
            },
            "required": ["employee_id"]
        }
    },
    {
        "name": "list_leave_requests",
        "description": (
            "List leave requests submitted by an employee. Use this when the user asks about "
            "pending, approved, or upcoming leave. Optional status filter."
        ),
        "input_schema": {
            "type": "object",
            "properties": {
                "employee_id": {"type": "string"},
                "status": {"type": "string", "enum": ["approved", "pending", "rejected"]}
            },
            "required": ["employee_id"]
        }
    }
]

# Map tool name -> Python function (used by the dispatcher in Step 6)
TOOL_FUNCTIONS = {
    "get_pto_balance": get_pto_balance,
    "list_leave_requests": list_leave_requests,
}