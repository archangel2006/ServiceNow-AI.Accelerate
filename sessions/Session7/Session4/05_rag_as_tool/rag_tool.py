import json
import chromadb
import anthropic
from chromadb.utils import embedding_functions
from pathlib import Path


# SETUP


anthropic_client = anthropic.Anthropic()

chroma_client = chromadb.Client()

ef = embedding_functions.SentenceTransformerEmbeddingFunction(
    model_name="all-MiniLM-L6-v2"
)

collection = chroma_client.get_or_create_collection(
    "pto_policy",
    embedding_function=ef,
    metadata={"hnsw:space": "cosine"}
)


# PTO POLICY


policy_text = """Annual Leave Policy

Global
Full-time employees accrue paid annual leave monthly. Baseline accrual is 1.25 days per month (15 days per year). Leave must be requested at least 2 weeks in advance. Carryover is capped at 5 days.

US
US employees receive 15 days of PTO per year.

IN
India employees receive 20 days of Earned Leave (EL) per year.

DE
German employees receive 30 days of paid annual leave per year. Unused leave carries over only until March 31 of the following year.

UK
UK employees receive 28 days of paid annual leave per year.
"""

chunks = [c.strip() for c in policy_text.split("\n\n") if c.strip()]
ids = [f"chunk_{i+1}" for i in range(len(chunks))]

collection.upsert(
    documents=chunks,
    ids=ids
)


# LOAD DATA


DATA = Path(__file__).parent.parent / "02_load_data_define_tools"

with open(DATA / "employees.json") as f:
    EMPLOYEES = {e["id"]: e for e in json.load(f)}

with open(DATA / "balances.json") as f:
    raw = json.load(f)

    BALANCES = {}

    for row in raw:
        BALANCES.setdefault(
            row["employee_id"],
            {}
        )[row["leave_type"]] = row["remaining_days"]

with open(DATA / "requests.json") as f:
    REQUESTS = json.load(f)

# TOOL FUNCTIONS


def get_pto_balance(employee_id, leave_type=None):

    if employee_id not in EMPLOYEES:
        return {"error": "Employee not found"}

    emp = EMPLOYEES[employee_id]

    balances = BALANCES.get(employee_id, {})

    if leave_type:
        return {
            "employee_id": employee_id,
            "name": emp["full_name"],
            "country": emp["country"],
            "leave_type": leave_type,
            "remaining_days": balances.get(leave_type)
        }

    return {
        "employee_id": employee_id,
        "name": emp["full_name"],
        "country": emp["country"],
        "balances": balances
    }


def list_leave_requests(employee_id, status=None):

    reqs = [
        r for r in REQUESTS
        if r["employee_id"] == employee_id
    ]

    if status:
        reqs = [
            r for r in reqs
            if r["status"] == status
        ]

    return {
        "employee_id": employee_id,
        "count": len(reqs),
        "requests": reqs
    }



# Make RAG itself a tool


def search_policy(question, n_results=3):
    """Search the PTO policy document for the most relevant chunks."""

    results = collection.query(
        query_texts=[question],
        n_results=n_results
    )

    return {
        "chunks": results["documents"][0]
    }



# TOOL SCHEMAS

tools = [

    {
        "name": "get_pto_balance",
        "description": (
            "Get an employee's remaining leave balance."
        ),
        "input_schema": {
            "type": "object",
            "properties": {
                "employee_id": {"type": "string"},
                "leave_type": {"type": "string"}
            },
            "required": ["employee_id"]
        }
    },

    {
        "name": "list_leave_requests",
        "description": (
            "List leave requests submitted by an employee."
        ),
        "input_schema": {
            "type": "object",
            "properties": {
                "employee_id": {"type": "string"},
                "status": {"type": "string"}
            },
            "required": ["employee_id"]
        }
    },

    {
        "name": "search_policy",
        "description": (
            "Search the company PTO / annual leave policy document. "
            "Use this for carryover rules, accrual rates, deadlines, "
            "and country-specific policy questions."
        ),
        "input_schema": {
            "type": "object",
            "properties": {
                "question": {
                    "type": "string"
                }
            },
            "required": ["question"]
        }
    }
]


# TOOL REGISTRY

TOOL_FUNCTIONS = {
    "get_pto_balance": get_pto_balance,
    "list_leave_requests": list_leave_requests,
    "search_policy": search_policy
}

# ASK LOOP

def ask(question):

    messages = [
        {
            "role": "user",
            "content": question
        }
    ]

    while True:

        response = anthropic_client.messages.create(
            model="claude-sonnet-4-6",
            max_tokens=1024,
            tools=tools,
            messages=messages
        )

        if response.stop_reason != "tool_use":
            return response.content[0].text

        messages.append(
            {
                "role": "assistant",
                "content": response.content
            }
        )

        tool_results = []

        for block in response.content:

            if block.type != "tool_use":
                continue

            fn = TOOL_FUNCTIONS[block.name]

            result = fn(**block.input)

            tool_results.append(
                {
                    "type": "tool_result",
                    "tool_use_id": block.id,
                    "content": json.dumps(result)
                }
            )

        messages.append(
            {
                "role": "user",
                "content": tool_results
            }
        )


# TEST

question = (
    "Lena (E003) wants to carry over her unused leave. "
    "How many days does she have and what is the German policy?"
)

answer = ask(question)

print(answer)


# SAVE OUTPUT

with open("output.txt", "w", encoding="utf-8") as f:

    f.write("RAG AS TOOL\n\n")

    f.write("Question:\n")
    f.write(question)
    f.write("\n\n")

    f.write("Answer:\n")
    f.write(answer)

print("Output saved to output.txt")