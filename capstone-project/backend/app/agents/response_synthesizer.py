"""
Generates concise user-facing responses from existing tool results.

This handles normal analyst questions.

Investment memo generation remains separate in memo_synthesizer.py.
"""

from app.agents.llm_client import call_structured


RESPONSE_SCHEMA = {
    "name": "draft_analyst_response",
    "description": "Produce a concise user-facing investment research response",
    "input_schema": {
        "type": "object",
        "properties": {
            "title": {
                "type": "string",
                "description": "Short response title"
            },
            "body": {
                "type": "string",
                "description": (
                    "Concise answer to the user's question. "
                    "Maximum 4 short paragraphs or 6 bullets."
                )
            },
            "citations": {
                "type": "array",
                "items": {"type": "string"},
                "description": "Source citations supporting the response"
            },
        },
        "required": ["title", "body", "citations"],
    },
}


def synthesize_response(
    question: str,
    tool_results: dict,
) -> dict:
    context = f"""
USER QUESTION:
{question}

TOOL RESULTS / EVIDENCE:
{tool_results}
"""

    return call_structured(
        system=(
            "You are an equity research assistant producing a concise "
            "user-facing answer.\n\n"

            "Use only the supplied tool results and evidence. "
            "Do not invent facts or use outside knowledge.\n\n"

            "Keep the answer concise. "
            "Do not write an essay. "
            "Use at most 4 short paragraphs or 6 bullets.\n\n"

            "Prioritize the most relevant findings for the user's question. "
            "Do not repeat all retrieved evidence.\n\n"

            "RAG documents are internal evidence. "
            "Do not reproduce the documents verbatim.\n\n"

            "Only include citations that are actually present in the "
            "supplied evidence."
        ),
        user_message=context,
        tool_schema=RESPONSE_SCHEMA,
    )