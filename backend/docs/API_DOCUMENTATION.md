# LEXORA AI API

## Base URL

`http://127.0.0.1:8001`

## `GET /`

Returns API name and description.

## `GET /health`

Example response:

```json
{"status":"ok"}
```

## `POST /api/v1/predict`

Request:

```json
{"message":"Where is my order?","conversation_id":"optional-session-id"}
```

The response contains:

- `conversation_id`
- `response`
- `detected_intent`
- `detected_language`
- `matched_regex`
- `extracted_entities`
- `conversation_state`
- `action_performed`
- `success`
- `order_details`

Numeric order IDs are accepted as four digits. Prefixed IDs follow `ORD1234` or `ORD-1234` syntax.

## `POST /api/v1/nlp/analyze`

Stateless intent, language, entity and regex analysis.

## `POST /api/v1/conversation/reset`

Request:

```json
{"conversation_id":"session-id"}
```

Clears pending workflow and confirmation state for that conversation.
