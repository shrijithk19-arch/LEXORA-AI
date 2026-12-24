# LEXORA AI development status

## Completed
- 20-order JSON database.
- Regex intent and entity central registry.
- Customer support conversations and follow-ups.
- Cancellation and address persistence.
- Refund and return checks from stored order data.
- Product exact, partial and simple misspelled-name lookup.
- 24-permutation test coverage plus real database validation.
- Manual language preference: English, Tamil, Kannada, Hindi, Telugu and Malayalam.
- Working FastAPI and React integration.
- Professional dark React chat interface with NLP diagnostics, language selection, order cards, typing and error states.
- Multiline chat input with Enter-to-send and Shift+Enter behavior.
- Natural unknown-query fallback and conversation-state follow-up handling.

## Verification commands

```powershell
.\venv\Scripts\python.exe -m pytest backend\tests -q
npm run build
```

## Known constraints
- Regex-only classification remains the primary NLP mechanism.
- Multilingual support uses centralized regex indicators and predefined local response dictionaries.
- External account, newsletter and payment operations remain limitations.
