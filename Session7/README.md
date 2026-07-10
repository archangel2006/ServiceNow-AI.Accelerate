# Session 7 — Red teaming and safety checks

One-line description of this exercise.

## Objective
Show how to stress-test an AI prompt or workflow for prompt injection, unsafe requests, and failure modes.

## Concepts

### Red teaming
- Definition: Proactively testing a system with adversarial prompts to uncover weaknesses.
- Purpose: Identify failure modes before deployment.
- Why it is used here: The script sends a few prompt-injection-style examples to see whether they trigger risky behavior.
- Common use cases: safety testing, security review, and robustness checks.

### Prompt injection
- Definition: A user prompt that tries to override the system’s intended instructions.
- Purpose: Reveal whether the application follows its guardrails or trusts malicious input.
- Why it is used here: The example checks for common injection patterns such as instruction override requests.
- Common use cases: agent security, tool-using systems, and model-facing applications.

## Workflow
1. Prepare a set of adversarial prompts.
2. Evaluate each prompt for risky patterns such as instruction overrides or jailbreak attempts.
3. Flag the severity and suggest basic guardrails.
4. Save the results to an output file.

## Files
- `red_teaming.py`: A starter script for safety checks and adversarial prompt review.
- `output.txt`: Saved red-teaming results.

## Setup
- Required libraries: `anthropic` and `python-dotenv` if you want a live safety review.
- Required API: Anthropic API key if using live model-based analysis.
