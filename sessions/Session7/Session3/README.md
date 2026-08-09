# Session 3 — Prompt engineering examples

One-line description of this exercise.

## Objective
Demonstrate weak prompts, zero-shot prompts, few-shot prompts, and chain-of-thought prompting using Claude.

## Concepts

### Prompt engineering
- Definition: Designing input text to influence model output.
- Purpose: Improve response relevance, format, and quality.
- Why it is used here: Each script shows a different prompt strategy for Claude.
- Common use cases: instruction tuning, task-specific prompts, and answer shaping.

### Zero-shot prompting
- Definition: Asking a model to perform a task without examples.
- Purpose: Test the model’s raw ability on an unseen task.
- Why it is used here: `zero_shot_prompt.py` sends a direct request without examples.
- Common use cases: quick classification, explanation, and summarization.

### Few-shot prompting
- Definition: Providing task examples alongside the prompt.
- Purpose: Show the model the expected format or reasoning style.
- Why it is used here: `few_shot_prompt.py` contrasts with zero-shot behavior through examples.
- Common use cases: pattern induction, classification, and guided generation.

### Chain-of-thought prompting
- Definition: Asking the model to reason step-by-step.
- Purpose: Elicit more structured thinking and better answers.
- Why it is used here: `chain_of_thought_prompt.py` encourages a more developed explanation.
- Common use cases: reasoning, planning, and multi-step problem solving.

## Workflow
1. Load environment variables.
2. Initialize the Anthropic client.
3. Build the prompt for the selected prompt style.
4. Send the prompt to Claude.
5. Print and save the response.

## Files
- `01_weak_prompts/weak_prompts.py`: Sends several basic prompts to Claude and saves responses.
- `02_zero_shot_prompts/zero_shot_prompt.py`: Demonstrates a direct task prompt without examples.
- `03_few_shot_prompts/few_shot_prompt.py`: Demonstrates prompt templates that include examples.
- `04_chain_of_thought_prompts/chain_of_thought_prompt.py`: Demonstrates prompting the model for a structured explanation.
- `Session 3 Workbook_Prompt Engineering.html`: Workbook content for this session.

## Setup
- Required libraries: `anthropic`, `python-dotenv`.
- Required API: Anthropic Claude credentials.
- Required configuration: `.env` with Anthropic API key values.
