# Session 6 — Evaluation and LLM-as-judge

One-line description of this exercise.

## Objective
Introduce a lightweight evaluation workflow for measuring answer quality and building a simple rubric-based review process.

## Concepts

### Evaluation
- Definition: Measuring whether an AI output meets quality expectations.
- Purpose: Compare responses against intended criteria instead of relying on intuition.
- Why it is used here: The script scores an answer using a simple rubric and reference answer.
- Common use cases: quality testing, model comparison, and release checks.

### LLM-as-judge
- Definition: Using a language model to judge the quality of another model's output.
- Purpose: Scale evaluation for outputs that are hard to judge with fixed rules alone.
- Why it is used here: The example shows how a judge-style workflow can be structured even in a simple starter form.
- Common use cases: output grading, moderation, and review workflows.

## Workflow
1. Define a question, reference answer, and candidate answer.
2. Apply rubric criteria such as correctness, completeness, and clarity.
3. Score the response and write feedback.
4. Save the evaluation results to an output file.

## Files
- `evaluation_framework.py`: A starter script for rubric-based evaluation and judging.
- `output.txt`: Saved evaluation output.

## Setup
- Required libraries: `anthropic` and `python-dotenv` if you want a live judge call.
- Required API: Anthropic API key if using live model-based evaluation.
