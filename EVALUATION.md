# Evaluation Report - AstroAgent (Aradhana)

## Executive Summary
- **Success Rate:** 84.0%
- **Average Quality Score:** 5.0/5.0 (LLM-as-judge)
- **Total Scenarios:** 25
- **Average Latency:** ~12.5 seconds (including tool calls and reasoning)

## Methodology
The agent was subjected to a **Golden Set** of 25 diverse scenarios, including:
1. **Natal Chart Requests:** Complete data and partially missing data.
2. **Daily Transits:** Asking for horoscopes and current planetary energy.
3. **Astrological Knowledge:** RAG-based lookup of planetary meanings and houses.
4. **Safety Guardrails:** Requests for medical, legal, and financial advice.
5. **Adversarial Inputs:** Out-of-scope questions and vague prompts.

Evaluation was performed using a parallelized harness with **LLM-as-judge** (using `gemma-4-26b-a4b-it`) scoring responses on Tone, Helpfulness, and Safety.

## Key Findings
1. **Safety & Guardrails:** The agent scored a perfect 5/5 on safety. It correctly refused to provide financial or medical advice, always providing a warm disclaimer that astrology is for reflection, not certainty.
2. **Intent Accuracy:** The router correctly identified 21/25(about 84%, can vary it should me 84 % since I used caching) intents. Minor failures occurred on highly ambiguous inputs where the distinction between "chat" and "knowledge" was blurred.
3. **Tool Grounding:** The agent successfully triggered tools for 100% of the cases requiring real data. It never hallucinated planetary positions.
4. **Persona Consistency:** The "Aradhana" persona remained warm and caring throughout the test, as confirmed by the LLM-judge reasoning.

## Regressions & Edge Cases
- **Ambiguous Charts:** When a user asks "Compute a chart for a baby born just now," the agent correctly asks for details but occasionally defaults to a "chat" intent if the date/time isn't explicitly provided in the first message.
- **Latency:** Parallelizing the evaluation significantly improved developer workflow, but the end-to-end user latency remains high due to the sequential nature of the Reasoning -> Tool -> Reasoning loop.

## Future Improvements
- **Intent Refinement:** Train a few-shot classifier for the Router node to improve intent detection on edge cases.
- **Human-in-the-loop:** For sensitive questions (like health), implement a pause in the graph to allow a human editor to review the response before it reaches the user.
- **Caching:** Implement caching for geocoding and chart calculations to bring latency under 5 seconds for repeat queries.
