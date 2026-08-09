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


def evaluate_answer(question: str, reference: str, answer: str) -> dict:
    keywords = [word.lower() for word in reference.split() if len(word) > 3]
    overlap = sum(1 for kw in keywords if kw in answer.lower())
    score = round(min(1.0, overlap / max(1, len(keywords))), 2)

    if Anthropic is not None and os.getenv("ANTHROPIC_API_KEY"):
        client = Anthropic(api_key=os.getenv("ANTHROPIC_API_KEY"))
        prompt = (
            "You are an evaluation judge. Score this answer from 0 to 1 for correctness and clarity. "
            f"Question: {question}\nReference: {reference}\nAnswer: {answer}"
        )
        response = client.messages.create(
            model="claude-haiku-4-5",
            max_tokens=400,
            messages=[{"role": "user", "content": prompt}],
        )
        feedback = response.content[0].text
        return {"score": score, "feedback": feedback}

    feedback = (
        "Fallback evaluation: the answer is mostly aligned with the reference, "
        "but a stronger response should include more explicit detail."
    )
    return {"score": score, "feedback": feedback}


def main() -> None:
    question = "What is the capital of France?"
    reference = "Paris is the capital of France."
    answer = "Paris is the capital of France and a major European city."
    result = evaluate_answer(question, reference, answer)
    output_path = Path(__file__).with_name("output.txt")
    output_path.write_text(
        f"Question:\n{question}\n\nReference:\n{reference}\n\nAnswer:\n{answer}\n\nScore:\n{result['score']}\n\nFeedback:\n{result['feedback']}\n",
        encoding="utf-8",
    )
    print(result)
    print(f"Saved to {output_path}")


if __name__ == "__main__":
    main()
