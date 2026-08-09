"""
Creates the sanitized package that is submitted from the analyst
to the investment manager for human review.

IMPORTANT:
The manager must not receive the analyst's raw conversation history.
Only the generated investment memo and a concise research summary
are included.
"""

from typing import Any


def create_review_package(
    memo: dict[str, Any],
    *,
    author: str,
    session_id: str | None = None,
) -> dict[str, Any]:
    """
    Create the sanitized analyst -> manager review package.

    The package intentionally excludes:
    - original user question
    - raw chat history
    - internal conversation messages
    - irrelevant agent traces

    It includes:
    - memo content
    - company/ticker
    - recommendation
    - confidence
    - citations
    - analyst identity
    - review status
    """

    if not memo:
        raise ValueError("Cannot create review package from empty memo")

    required_fields = [
        "ticker",
        "company",
        "thesis",
        "confidence",
        "summary",
        "citations",
    ]

    missing = [
        field
        for field in required_fields
        if field not in memo
    ]

    if missing:
        raise ValueError(
            f"Memo missing required fields: {', '.join(missing)}"
        )

    return {
        "memo": {
            "ticker": memo["ticker"],
            "company": memo["company"],
            "thesis": memo["thesis"],
            "confidence": memo["confidence"],
            "summary": memo["summary"],
            "citations": memo["citations"],
        },
        "analyst": {
            "author": author,
        },
        "review": {
            "status": "pending",
            "manager": None,
            "decision": None,
            "comments": None,
        },
        "session_id": session_id,
    }


def update_review_decision(
    review_package: dict[str, Any],
    *,
    manager: str,
    decision: str,
    comments: str | None = None,
) -> dict[str, Any]:
    """
    Record the human manager's review decision.

    The agent does not call this automatically.
    This is intended to be triggered by a human action/button.
    """

    valid_decisions = {
        "approved",
        "rejected",
        "revision_requested",
    }

    if decision not in valid_decisions:
        raise ValueError(
            f"Invalid review decision: {decision}"
        )

    updated = dict(review_package)

    updated["review"] = {
        **review_package.get("review", {}),
        "status": decision,
        "manager": manager,
        "decision": decision,
        "comments": comments,
    }

    return updated