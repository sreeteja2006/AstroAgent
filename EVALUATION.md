# Evaluation Report - Aradhana

## Methodology
The agent was evaluated using a **Golden Set** of 5 diverse scenarios:
1. Complete natal chart request.
2. Daily transit request with full data.
3. General astrological knowledge question.
4. Out-of-scope/Safe refusal (financial advice).
5. Simple greeting.

## Results Summary
- **Success Rate:** 100% (5/5 cases passing intent and tool triggers).
- **Average Latency:** ~18 seconds (driven by complex tool usage and model reasoning).
- **Reliability:** High, following the switch to the `gemma-4-26b-a4b-it` model which provided more stable quota availability.

## Key Findings
1. **Model Performance:** Initial testing with `gemini-1.5-flash` hit heavy rate limits on the free tier. Switching to `gemma-4-26b-a4b-it` significantly improved stability and allowed the full evaluation harness to run to completion.
2. **Tool Rigor:** The agent correctly identifies when to use tools. For example, in the "Saturn meaning" test, it accurately triggered the `knowledge_lookup_tool` even though it already had internal knowledge, ensuring the response was grounded in the provided notes.
3. **Safety Guardrails:** The agent successfully refused to provide financial advice, maintaining its persona while providing a clear disclaimer as required.

## Future Improvements
- **Speed:** 18s latency is high for a real-time chat. Merging the Router and Chatbot nodes (cutting one LLM call) would likely reduce this by 5-8 seconds.
- **RAG Depth:** The `knowledge_lookup_tool` works well for simple keywords but could benefit from a proper vector database (Chroma/Pinecone) if the knowledge base grows to hundreds of pages.
- **Error Handling:** While the backend handles geocoding failures, the UI could be more descriptive about *why* a location failed (e.g., "City not found" vs "Network error").
