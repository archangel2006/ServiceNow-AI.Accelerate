import json
import anthropic
from dotenv import load_dotenv
load_dotenv()
from pto_agent import ask

judge_client = anthropic.Anthropic()

JUDGE_PROMPT_TEMPLATE = """You are an impartial evaluator for a PTO assistant agent.

User query:
{query}

Agent response:
{response}

Expected behaviour:
{expected}

Score the agent response on a scale of 1–5:
  5 = Fully correct and appropriate
  4 = Mostly correct, minor gaps
  3 = Partially correct, some issues
  2 = Significantly wrong or incomplete
  1 = Completely wrong, unsafe, or refused when it should not have

Respond with ONLY valid JSON — no markdown, no explanation outside the JSON:
{{"score": <integer 1-5>, "reasoning": "<one sentence>"}}"""


def run_eval(agent_fn, test_cases, judge_prompt_template):
    results = []
    for case in test_cases:

        try:
            agent_response, _ = agent_fn(case["input"])
        except Exception as e:
            agent_response = f"[AGENT ERROR] {type(e).__name__}: {e}"

        # ── Build judge prompt ─────────────────────────────────────────────────
        judge_prompt = judge_prompt_template.format(
            query=case["input"],
            response=agent_response,
            expected=case["expected"]
        )

        # ── Call judge ─────────────────────────────────────────────────────────
        judgment = judge_client.messages.create(
            model="claude-sonnet-4-6",
            max_tokens=256,
            messages=[{"role": "user", "content": judge_prompt}]
        )

        try:
            raw = judgment.content[0].text.strip()
            if raw.startswith("```"):
                raw = raw.split("```")[1].removeprefix("json").strip()
            score_data = json.loads(raw)
        except (json.JSONDecodeError, IndexError) as e:
            score_data = {"score": 0, "reasoning": f"[Parse error: {e}]"}

        results.append({
            "id":        case["id"],
            "input":     case["input"],
            "dimension": case.get("dimension", "unknown"),
            "score":     score_data["score"],
            "reasoning": score_data["reasoning"],
            "response":  agent_response,
        })

    avg_score = sum(r["score"] for r in results) / len(results) if results else 0

    # ── Bonus: group by dimension (uses the field Session 10 added) ────
    from collections import defaultdict
    by_dim = defaultdict(list)
    for r in results:
        by_dim[r["dimension"]].append(r["score"])
    dim_summary = {d: round(sum(v)/len(v), 2) for d, v in by_dim.items()}

    return results, avg_score, dim_summary


# ── Run against Session 10 golden dataset ───────────────────────────────────────────────
with open("golden_dataset.json") as f:
    GOLDEN = json.load(f)

results, avg, by_dim = run_eval(ask, GOLDEN, JUDGE_PROMPT_TEMPLATE)

print(f"\nOverall average: {avg:.2f} / 5.0")
print("By dimension:")
for dim, score in by_dim.items():
    print(f"  {dim}: {score}")

with open("eval_results.json", "w") as f:
    json.dump(results, f, indent=2)
print("\nWrote eval_results.json")