# rbac: capability matrix, enforced in routes/services, not in prompts ----

PERMISSIONS = {
    "analyst": {
        "research_company",
        "compare_companies",
        "generate_memo",
        "submit_memo",
        "view_own_memos",
    },
    "manager": {
        "view_all_memos",
        "review_memo",
        "approve_memo",
        "reject_memo",
        "request_revision",
    },
}


# rbac: check whether a role is allowed to perform an action --------------

def can(role: str, action: str) -> bool:
    return action in PERMISSIONS.get(role, set())