# LEXORA AI feature audit

## Existing and working
- FastAPI `/health`, `/predict`, `/nlp/analyze`, and conversation reset routes.
- React soft-glass chat and NLP dashboard.
- Centralized Python `re` pattern registry.
- 20 fictional JSON orders with unique IDs.
- Numeric and prefixed order lookup.
- Cancellation confirmation and JSON persistence.
- Conversation state and in-memory session isolation.
- English, Tamil, Kannada and Hindi intent detection.

## Repaired in this continuation
- Explicit 4-digit numeric extraction and validation.
- Multiple order IDs in one message.
- Prefixed and numeric order normalization.
- Address-change follow-up and JSON persistence.
- Follow-up questions using the most recently extracted order.
- Product exact, partial and simple misspelling lookup.
- Manual language preference storage in conversation state.
- Telugu and Malayalam selector options.
- API request support for `selected_language` and legacy `language`.

## Remaining limitations
- No external translation provider is configured. The built-in Romanized-language response dictionary is the fallback.
- Streaming is represented by the existing loading/typing indicator; no WebSocket or SSE channel is configured.
- Conversation state is in memory, not persisted across backend restarts.
- Spelling correction uses bounded in-process Levenshtein matching, not an external NLP or ML model.
