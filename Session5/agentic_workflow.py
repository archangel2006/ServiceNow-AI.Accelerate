from pathlib import Path
import os

try:
    from anthropic import Anthropic
    from dotenv import load_dotenv
except ImportError:  # pragma: no cover - optional dependency path
    Anthropic = None
    load_dotenv = None


if load_dotenv is not None:
    load_dotenv()


def get_weather(location: str) -> str:
    return f"The weather in {location} is sunny and 28°C."


def calculate(expression: str) -> str:
    try:
        result = eval(expression, {"__builtins__": {}}, {})
        return f"Result: {result}"
    except Exception as exc:
        return f"Calculation error: {exc}"


def run_agent(question: str) -> str:
    if Anthropic is not None and os.getenv("ANTHROPIC_API_KEY"):
        client = Anthropic(api_key=os.getenv("ANTHROPIC_API_KEY"))
        prompt = (
            "You are a small tool-using agent. "
            "Use the tools when helpful. "
            f"Question: {question}"
        )
        response = client.messages.create(
            model="claude-haiku-4-5",
            max_tokens=500,
            messages=[{"role": "user", "content": prompt}],
        )
        return response.content[0].text

    if "weather" in question.lower():
        location = "Hyderabad"
        return f"Tool call: get_weather({location}) => {get_weather(location)}"

    if any(op in question for op in ["+", "-", "*", "/"]):
        return f"Tool call: calculate({question}) => {calculate(question)}"

    return "Fallback response: this is a local workflow demo without a live model connection."


def main() -> None:
    question = "What is the weather in Hyderabad and what is 12 * 5?"
    answer = run_agent(question)
    output_path = Path(__file__).with_name("output.txt")
    output_path.write_text(f"Question:\n{question}\n\nAnswer:\n{answer}\n", encoding="utf-8")
    print(answer)
    print(f"Saved to {output_path}")


if __name__ == "__main__":
    main()
