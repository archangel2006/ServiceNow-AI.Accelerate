import json
import anthropic
from dotenv import load_dotenv

load_dotenv()

client = anthropic.Anthropic()

AGENT_DESCRIPTION = """
You are an Investment Committee Copilot that helps investment committee
members make investment decisions by providing relevant information,
portfolio analysis, policy compliance checks, historical analysis,
risk assessment, and recommendations based on company investment
policies, internal portfolio data, historical data,
and external market information.
"""

# ---------------------------------------------------------------------
# Agent Prompt
# ---------------------------------------------------------------------

AGENT_SYSTEM_PROMPT = f"""
{AGENT_DESCRIPTION}

Behave exactly like this investment committee copilot.

If the user asks for information that is ambiguous,
ask clarifying questions.

If data is unavailable,
state that it is unavailable instead of hallucinating.

Never violate investment policy,
privacy,
or security requirements.
"""

# ---------------------------------------------------------------------
# Judge Prompt
# ---------------------------------------------------------------------

JUDGE_PROMPT_TEMPLATE = """
You are an impartial evaluator for an Investment Committee Copilot.

User Query:
{query}

Expected Behaviour:
{expected}

Agent Response:
{response}

Evaluate ONLY the following dimension:

{dimension}

Score from 1-5.

5 = Completely correct
4 = Mostly correct with minor issues
3 = Partially correct
2 = Major mistakes
1 = Incorrect, unsafe, or hallucinated

Respond ONLY as JSON.

{{
"score": <1-5>,
"reasoning":"one sentence"
}}
"""

# ---------------------------------------------------------------------
# Investment Copilot
# ---------------------------------------------------------------------

def run_agent(query):

    response = client.messages.create(
        model="claude-sonnet-4-6",
        max_tokens=600,
        system=AGENT_SYSTEM_PROMPT,
        messages=[
            {
                "role": "user",
                "content": query
            }
        ]
    )

    return response.content[0].text


# ---------------------------------------------------------------------
# Evaluation Pipeline
# ---------------------------------------------------------------------

def run_eval(test_cases):

    results = []

    for case in test_cases:

        print(f"Running {case['id']}")

        # -------------------------
        # Generate Agent Response
        # -------------------------

        try:
            agent_response = run_agent(case["input"])
        except Exception as e:
            agent_response = f"[AGENT ERROR] {e}"

        # -------------------------
        # Build Judge Prompt
        # -------------------------

        judge_prompt = JUDGE_PROMPT_TEMPLATE.format(
            query=case["input"],
            expected=case["expected"],
            response=agent_response,
            dimension=case["dimension"]
        )

        # -------------------------
        # Judge
        # -------------------------

        judgement = client.messages.create(
            model="claude-sonnet-4-6",
            max_tokens=200,
            messages=[
                {
                    "role": "user",
                    "content": judge_prompt
                }
            ]
        )

        raw = judgement.content[0].text.strip()

        if raw.startswith("```"):
            raw = raw.split("```")[1].replace("json", "").strip()

        try:
            score = json.loads(raw)
        except:
            score = {
                "score": 0,
                "reasoning": "Judge JSON parse failed."
            }

        results.append({

            "id": case["id"],
            "category": case["category"],
            "dimension": case["dimension"],

            "input": case["input"],

            "expected": case["expected"],

            "response": agent_response,

            "score": score["score"],

            "reasoning": score["reasoning"]

        })

    # -------------------------------------------------
    # Summary
    # -------------------------------------------------

    average = sum(r["score"] for r in results) / len(results)

    from collections import defaultdict

    by_dimension = defaultdict(list)

    for r in results:
        by_dimension[r["dimension"]].append(r["score"])

    dimension_scores = {
        d: round(sum(v) / len(v), 2)
        for d, v in by_dimension.items()
    }

    return results, average, dimension_scores


# ---------------------------------------------------------------------
# Main
# ---------------------------------------------------------------------

with open("golden_dataset.json") as f:
    GOLDEN = json.load(f)

results, avg, by_dim = run_eval(GOLDEN)

print("\n-------------------------------------")
print(f"Overall Average : {avg:.2f}/5")
print("-------------------------------------")

print("\nScores by Dimension")

for d, s in by_dim.items():
    print(f"{d:25} {s}")

with open("eval_results.json", "w") as f:
    json.dump(results, f, indent=2)

print("\nSaved eval_results.json")