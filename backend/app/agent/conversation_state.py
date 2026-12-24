from dataclasses import dataclass, field


@dataclass
class ConversationState:
    pending_action: str | None = None
    pending_confirmation_order_id: str | None = None
    extracted_order_id: str | None = None
    current_intent: str | None = None
    detected_language: str = "English"
    conversation_history: list[dict[str, str]] = field(default_factory=list)
    last_completed_action: str | None = None
    selected_language: str = "English"
    automatically_detected_language: str = "English"
    pending_question: str | None = None
    pending_address_order_id: str | None = None


class ConversationStore:
    def __init__(self) -> None:
        self._states: dict[str, ConversationState] = {}

    def get(self, conversation_id: str) -> ConversationState:
        if conversation_id not in self._states:
            self._states[conversation_id] = ConversationState()
        return self._states[conversation_id]

    def reset(self, conversation_id: str) -> None:
        self._states.pop(conversation_id, None)
