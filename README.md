# LEXORA AI

LEXORA AI is a multilingual, regex-only customer-support chatbot for an e-commerce environment. It combines a FastAPI backend, a React and TypeScript interface, deterministic Python regex patterns, and a local JSON order database.

The application supports English and Romanized Tamil, Kannada, and Hindi. It can recognize support intents, extract order IDs and contact details, retain conversation context, retrieve demo order information, and guide users through confirmation-based workflows.

## Problem Statement

Customers often need quick answers about orders, deliveries, refunds, payments, cancellations, returns, and account-related questions. LEXORA AI demonstrates a lightweight support assistant that uses transparent rule-based NLP without external machine-learning models or paid language services.

## Objectives

- Provide a multilingual customer-care chat experience.
- Recognize common support intents using Python regular expressions.
- Retrieve order details from an existing local JSON database.
- Preserve each conversation's language and workflow state.
- Provide confirmation-gated cancellation and address-update demonstrations.
- Present regex analysis in a separate NLP intelligence view.
- Keep all customer-facing responses local, deterministic, and configurable.

## Key Features

- Regex-based intent recognition and entity extraction.
- English, Tamil, Kannada, and Hindi language handling.
- Manual language selection and automatic language detection.
- Conversation isolation through unique conversation IDs.
- Order lookup for stored IDs and ORD-prefixed IDs.
- Previous-order context for follow-up questions.
- Cancellation confirmation and address-change workflows.
- Refund status and return eligibility lookup from stored order fields.
- Professional dark chat interface with suggested questions, order cards, timestamps, loading, and error states.
- NLP Intelligence dashboard showing intent, language, regex match, entities, and conversation state.
- Responsive desktop, tablet, and mobile layout.

## Technology Stack

### Frontend

- React 18
- TypeScript
- Vite
- Modern CSS

### Backend

- Python
- FastAPI
- Pydantic
- Python `re` module
- JSON-based demo order storage

### Testing

- Pytest
- FastAPI TestClient

## Architecture and Workflow

```text
React / TypeScript Frontend
            |
            | POST /api/v1/predict
            v
FastAPI API Layer
            |
            v
Dialogue Manager
            |
            +--> Language Detection
            +--> Regex Intent Recognition
            +--> Entity Extraction
            +--> Conversation State
            +--> Order Lookup
            +--> Central Response Generator
            |
            v
JSON Order Database
```

For each message, the backend identifies or preserves the language, matches an intent, extracts available entities, updates the conversation state, and generates a language-specific response.

## Project Structure

```text
LEXORA-AI/
├── backend/
│   ├── app/
│   │   ├── agent/
│   │   │   ├── conversation_state.py
│   │   │   ├── dialogue_manager.py
│   │   │   ├── entity_extractor.py
│   │   │   ├── order_lookup.py
│   │   │   ├── regex_faq_engine.py
│   │   │   ├── regex_patterns.py
│   │   │   └── response_generator.py
│   │   ├── data/
│   │   │   └── orders.json
│   │   ├── language/
│   │   │   └── language_detector.py
│   │   └── main.py
│   ├── docs/
│   ├── tests/
│   └── requirements.txt
├── src/
│   ├── App.tsx
│   ├── main.tsx
│   └── styles.css
├── index.html
├── package.json
├── package-lock.json
└── README.md
```

## Prerequisites

- Python 3.10 or newer
- Node.js 18 or newer
- npm

## Installation

Clone the repository and enter the project directory:

```powershell
git clone https://github.com/shrijithk19-arch/LEXORA-AI.git
cd LEXORA-AI
```

Create and activate a Python virtual environment:

```powershell
python -m venv venv
.\venv\Scripts\Activate.ps1
python -m pip install -r backend\requirements.txt
```

Install frontend dependencies:

```powershell
npm install
```

## Environment Variables

The frontend supports an optional API base URL.

Create a local `.env` file if needed:

```env
VITE_API_BASE_URL=http://127.0.0.1:8000
```

Do not commit real credentials or `.env` files. The current demo does not require API keys or secrets.

## Running the Project

Start the backend:

```powershell
.\venv\Scripts\python.exe -m uvicorn app.main:app --app-dir backend --reload --host 127.0.0.1 --port 8000
```

Start the frontend in a second terminal:

```powershell
npm run dev
```

Open the Vite URL displayed in the terminal, normally `http://127.0.0.1:5173`.

## API Endpoints

| Method | Endpoint | Purpose |
|---|---|---|
| `GET` | `/` | API service information |
| `GET` | `/health` | Backend health check |
| `POST` | `/api/v1/predict` | Process a chat message with conversation and language context |
| `POST` | `/api/v1/nlp/analyze` | Return stateless regex and NLP analysis |
| `POST` | `/api/v1/conversation/reset` | Reset an isolated conversation |

Example prediction request:

```json
{
  "message": "Where is my order?",
  "conversation_id": "example-conversation",
  "selected_language": "English"
}
```

## Testing

Run backend tests:

```powershell
.\venv\Scripts\python.exe -m pytest backend\tests -q
```

Create the frontend production build:

```powershell
npm run build
```

## Data and Demo Constraints

Order records are read from `backend/app/data/orders.json`. The application reports fields stored in that file and does not fabricate customer, product, delivery, or refund details.

Cancellation updates are persisted only in the demo JSON database. They are confirmation-gated and should not be treated as integration with a real e-commerce order system.

## Future Improvements

- Add persistent server-side conversation storage.
- Add real e-commerce order and account integrations.
- Expand multilingual spellings and mixed-language coverage.
- Add automated frontend browser tests.
- Add optional role-based access for support operations.
- Add structured logging and production monitoring.

## Author

GitHub: [shrijithk19-arch](https://github.com/shrijithk19-arch)
