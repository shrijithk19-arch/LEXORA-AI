import re

from ..language.language_detector import detect_language_result, normalize_language
from .conversation_state import ConversationState, ConversationStore
from .entity_extractor import extract_entities
from .order_lookup import (
    is_cancellation_eligible,
    is_return_eligible,
    lookup_order,
    update_order,
)
from .regex_faq_engine import normalize_whitespace, recognize_question
from .regex_patterns import COMPILED_PATTERNS, REGEX_PATTERNS
from .response_generator import generate_response


LANGUAGE_NAMES = {
    "en": "English", "ta": "Tamil", "kn": "Kannada", "hi": "Hindi",
    "te": "Telugu", "ml": "Malayalam",
}
NAME_TO_CODE = {"English": "en", "Tamil": "ta", "Kannada": "kn", "Hindi": "hi", "Telugu": "te", "Malayalam": "ml"}


def _order_details(order: dict[str, object]) -> dict[str, object]:
    return {
        "order_id": order["order_id"],
        "customer_name": order["customer_name"],
        "product_name": order["product_name"],
        "product_category": order["product_category"],
        "order_date": order["order_date"],
        "delivery_date": order["delivery_date"],
        "order_status": order["order_status"],
        "payment_status": order["payment_status"],
        "tracking_id": order["tracking_id"],
        "cancellation_status": order["cancellation_status"],
        "refund_status": order["refund_status"],
        "delivery_address": order["delivery_address"],
    }


def _language_clarification() -> str:
    return "Please choose a language: English, Tamil (Romanized), Kannada (Romanized), or Hindi (Romanized)."


def _ask_id(code: str) -> str:
    return {
        "en": "Please provide your 4-digit or ORD-prefixed order ID.",
        "ta": "Ungal 4-digit or ORD-prefix order ID-ai sollunga.",
        "kn": "Dayavittu nimma 4-digit athava ORD-prefix order ID heli.",
        "hi": "Kripya apna 4-digit ya ORD-prefixed order ID batayein.",
    }[code]


def _invalid_id(code: str) -> str:
    return {
        "en": "I couldn't find that order ID in my records. Please check it and try again.",
        "ta": "Indha order ID records-la kidaikkalai. ID-a check panni try pannunga.",
        "kn": "Ee order ID records nalli sikkilla. Dayavittu marubaarige ID check madi.",
        "hi": "Ye order ID records mein nahi mili. Kripya ID dobara check karein.",
    }[code]


def _cancel_prompt(code: str) -> str:
    return {
        "en": "Would you like to proceed with cancellation? Please reply Yes or No.",
        "ta": "Cancellation confirm pannaama? Aamaam illai sollunga.",
        "kn": "Cancellation confirm maadabekaa? Haudu athava Beda heli.",
        "hi": "Kya aap cancellation confirm karna chahenge? Haan ya Nahi batayein.",
    }[code]


def _cancel_success(code: str) -> str:
    return {
        "en": "Your order has been successfully cancelled in the demo database.",
        "ta": "Ungal order demo database-la successfully cancel aagiruchu.",
        "kn": "Nimma order demo database nalli cancel maadide.",
        "hi": "Aapka order demo database mein safaltapurvak cancel kar diya gaya hai.",
    }[code]


def _cancel_declined(code: str) -> str:
    return {
        "en": "Cancellation was not changed. Your order was not cancelled.",
        "ta": "Cancellation stop pannitom. Ungal order cancel aagala.",
        "kn": "Cancellation niroadhiside. Nimma order cancel aagilla.",
        "hi": "Cancellation rok diya gaya. Aapka order cancel nahi hua.",
    }[code]


def _order_lookup(order: dict[str, object], code: str) -> str:
    return {
        "en": f"I found order {order['order_id']} for {order['customer_name']}. Product: {order['product_name']}. Status: {order['order_status']}. Delivery date: {order['delivery_date']}. Tracking: {order['tracking_id']}.",
        "ta": f"Order {order['order_id']}: {order['customer_name']}-oda order. Product: {order['product_name']}. Status: {order['order_status']}. Delivery: {order['delivery_date']}. Tracking: {order['tracking_id']}.",
        "kn": f"Order {order['order_id']}: {order['customer_name']} nanna order. Product: {order['product_name']}. Status: {order['order_status']}. Delivery: {order['delivery_date']}. Tracking: {order['tracking_id']}.",
        "hi": f"Order {order['order_id']} {order['customer_name']} ka hai. Product: {order['product_name']}. Status: {order['order_status']}. Delivery: {order['delivery_date']}. Tracking: {order['tracking_id']}.",
    }[code]


class DialogueManager:
    def __init__(self) -> None:
        self.conversations = ConversationStore()

    def reset(self, conversation_id: str) -> None:
        self.conversations.reset(conversation_id)

    def _base_result(
        self,
        conversation_id: str,
        state: ConversationState,
        response: str,
        intent: str | None,
        pattern_name: str | None,
        matched_regex: str | None,
        entities: dict[str, object],
        action: str,
        success: bool,
        clarification_required: bool = False,
        order_details: dict[str, object] | None = None,
        language_result: dict[str, object] | None = None,
    ) -> dict[str, object]:
        state.conversation_history.append({"role": "assistant", "text": response})
        state.current_intent = intent
        code = NAME_TO_CODE.get(state.detected_language, "en")
        return {
            "conversation_id": conversation_id,
            "response": response,
            "category": intent,
            "detected_intent": intent,
            "detected_language": state.detected_language,
            "language": state.detected_language,
            "language_code": code,
            "response_language": state.detected_language,
            "language_detection": language_result,
            "pattern_name": pattern_name,
            "matched_regex": matched_regex,
            "extracted_entities": entities,
            "entities": entities,
            "conversation_state": {
                "pending_action": state.pending_action,
                "pending_confirmation_order_id": state.pending_confirmation_order_id,
                "extracted_order_id": state.extracted_order_id,
                "current_intent": state.current_intent,
                "detected_language": state.detected_language,
                "selected_language": state.selected_language,
                "automatically_detected_language": state.automatically_detected_language,
                "pending_question": state.pending_question,
                "last_completed_action": state.last_completed_action,
                "history_length": len(state.conversation_history),
            },
            "action_performed": action,
            "success": success,
            "order_details": order_details,
            "clarification_required": clarification_required,
            "action": action,
            "matched_pattern": matched_regex,
        }

    def respond(
        self,
        conversation_id: str,
        message: str,
        manual_language: str | None = None,
    ) -> dict[str, object]:
        normalized = normalize_whitespace(message)
        state = self.conversations.get(conversation_id)
        state.conversation_history.append({"role": "user", "text": normalized})

        if manual_language:
            state.selected_language = manual_language
            state.automatically_detected_language = "Manual"

        previous_name = state.detected_language
        previous_code = NAME_TO_CODE.get(previous_name, "en")
        language_result = detect_language_result(
            normalized,
            selected_language=previous_name,
            manual_language=manual_language,
            previous_language=previous_name,
        )

        if manual_language:
            code = normalize_language(manual_language) or previous_code
        else:
            code = str(language_result["language"])

        if code not in {"en", "ta", "kn", "hi"}:
            state.detected_language = LANGUAGE_NAMES.get(code, "English")
            active_code = "en"
        else:
            state.detected_language = LANGUAGE_NAMES[code]
            active_code = code
        state.automatically_detected_language = state.detected_language

        # Manual or regex language-switch phrase.
        lower = normalized.lower()
        switch_match = re.search(
            r"\b(switch|change|talk|pesu|madi|karo|maath|badal)\b.*"
            r"\b(english|angrezi|tamil|thamizh|kannada|hindi)\b",
            lower,
        )
        if switch_match:
            if "angrezi" in lower or "english" in lower:
                switch_name = "English"
            elif "tamil" in lower or "thamizh" in lower:
                switch_name = "Tamil"
            elif "kannada" in lower:
                switch_name = "Kannada"
            elif "hindi" in lower:
                switch_name = "Hindi"
            else:
                switch_name = None
            if switch_name:
                state.detected_language = switch_name
                state.selected_language = switch_name
                active_code = NAME_TO_CODE[switch_name]
                state.last_completed_action = "language_changed"
                return self._base_result(
                    conversation_id, state,
                    f"Language set to {switch_name}.",
                    "LANGUAGE_SWITCH", "LANGUAGE_SWITCH", r"\b(switch|change|talk)\b.*language",
                    extract_entities(normalized), "language_changed", True,
                    language_result=language_result,
                )

        # Ambiguous messages ask for clarification, except follow-ups/confirmations.
        if language_result["confidence"] == "low" and not state.pending_action and not state.pending_confirmation_order_id:
            return self._base_result(
                conversation_id, state, _language_clarification(),
                None, None, None, extract_entities(normalized),
                "language_clarification", False, clarification_required=True,
                language_result=language_result,
            )

        is_followup_id = bool(re.search(r"(?<!\d)\d{4}(?!\d)", normalized)) or bool(
            re.search(r"\bORD[- ]?\d{4,10}\b", normalized, re.IGNORECASE)
        )
        entities = extract_entities(normalized, expecting_order_id=bool(state.pending_action or is_followup_id))

        # Yes/no confirmation is checked before intent recognition.
        if state.pending_confirmation_order_id:
            confirmation_name = {
                "en": ("CONFIRMATION", "DECLINE"),
                "ta": ("CONFIRMATION_TAMIL", "DECLINE_TAMIL"),
                "kn": ("CONFIRMATION_KANNADA", "DECLINE_KANNADA"),
                "hi": ("CONFIRMATION_HINDI", "DECLINE_HINDI"),
            }[active_code]
            if COMPILED_PATTERNS[confirmation_name[0]].fullmatch(normalized):
                order_id = state.pending_confirmation_order_id
                updated = update_order(order_id, {"order_status": "Cancelled", "cancellation_status": "Cancelled"})
                state.pending_confirmation_order_id = None
                state.pending_action = None
                if updated:
                    state.last_completed_action = "order_cancelled"
                    return self._base_result(
                        conversation_id, state, _cancel_success(active_code),
                        "CANCEL_ORDER", confirmation_name[0], REGEX_PATTERNS[confirmation_name[0]],
                        entities, "order_cancelled", True, order_details=_order_details(updated),
                        language_result=language_result,
                    )
                return self._base_result(
                    conversation_id, state,
                    "Cancellation could not be saved. Please try again." if active_code == "en"
                    else ("Cancellation save panna mudiyala." if active_code == "ta"
                          else ("Cancel save maadalu aagilla." if active_code == "kn"
                                else "Cancellation save nahi ho saka. Kripya phir try karein.")),
                    "CANCEL_ORDER", confirmation_name[0], REGEX_PATTERNS[confirmation_name[0]],
                    entities, "cancellation_failed", False, language_result=language_result,
                )
            if COMPILED_PATTERNS[confirmation_name[1]].fullmatch(normalized):
                state.pending_confirmation_order_id = None
                state.pending_action = None
                state.last_completed_action = "cancellation_declined"
                return self._base_result(
                    conversation_id, state, _cancel_declined(active_code),
                    "CANCEL_ORDER", confirmation_name[1], REGEX_PATTERNS[confirmation_name[1]],
                    entities, "cancellation_declined", True, language_result=language_result,
                )
            return self._base_result(
                conversation_id, state, _cancel_prompt(active_code),
                "CANCEL_ORDER", None, None, entities,
                "awaiting_cancellation_confirmation", True, clarification_required=True,
                language_result=language_result,
            )

        # Address follow-up.
        if state.pending_address_order_id:
            address_match = COMPILED_PATTERNS["ADDRESS_TEXT"].fullmatch(normalized)
            if address_match:
                updated = update_order(state.pending_address_order_id, {"delivery_address": normalized})
                state.pending_address_order_id = None
                state.pending_action = None
                state.pending_question = None
                if updated:
                    message_by_language = {
                        "en": "The delivery address has been updated in the demo database.",
                        "ta": "Delivery address demo database-la update aagiruchu.",
                        "kn": "Delivery address demo database nalli update aagide.",
                        "hi": "Delivery address demo database mein update ho gaya hai.",
                    }
                    return self._base_result(
                        conversation_id, state, message_by_language[active_code],
                        "ADDRESS_CHANGE", "ADDRESS_TEXT", REGEX_PATTERNS["ADDRESS_TEXT"],
                        entities, "delivery_address_updated", True, order_details=_order_details(updated),
                        language_result=language_result,
                    )
            return self._base_result(
                conversation_id, state,
                "Please provide a complete delivery address." if active_code == "en"
                else ("Complete delivery address-a sollunga." if active_code == "ta"
                      else ("Dayavittu sampurna delivery address heli." if active_code == "kn"
                            else "Kripya poora delivery address batayein.")),
                "ADDRESS_CHANGE", "ADDRESS_TEXT", REGEX_PATTERNS["ADDRESS_TEXT"],
                entities, "awaiting_delivery_address", True, clarification_required=True,
                language_result=language_result,
            )

        # Pending order ID workflow.
        if state.pending_action:
            supplied_id = entities["order_id"]
            if supplied_id:
                order = lookup_order(supplied_id)
                if order:
                    state.extracted_order_id = str(order["order_id"])
                    action = state.pending_action
                    details = _order_details(order)
                    state.pending_action = None

                    if action == "cancel":
                        if not is_cancellation_eligible(order):
                            response = {
                                "en": f"This order cannot be cancelled because it is '{order['order_status']}'.",
                                "ta": f"Order '{order['order_status']}' state-la irukku, cancel panna mudiyathu.",
                                "kn": f"Order '{order['order_status']}' sthitiyalli ide, cancel maadalu aagalla.",
                                "hi": f"Order '{order['order_status']}' state mein hai, isliye cancel nahi ho sakta.",
                            }[active_code]
                            return self._base_result(
                                conversation_id, state, response, "CANCEL_ORDER", "ORDER_ID",
                                REGEX_PATTERNS["ORDER_ID"], entities, "cancellation_unavailable", False,
                                order_details=details, language_result=language_result,
                            )
                        state.pending_confirmation_order_id = str(order["order_id"])
                        response = f"{order['customer_name']} - {order['product_name']}. {_cancel_prompt(active_code)}"
                        return self._base_result(
                            conversation_id, state, response, "CANCEL_ORDER", "ORDER_ID",
                            REGEX_PATTERNS["ORDER_ID"], entities, "awaiting_cancellation_confirmation", True,
                            clarification_required=True, order_details=details, language_result=language_result,
                        )

                    if action == "refund":
                        state.last_completed_action = "refund_status_checked"
                        refund = {
                            "en": f"Refund status for order {order['order_id']}: {order['refund_status']}.",
                            "ta": f"Order {order['order_id']} refund status: {order['refund_status']}.",
                            "kn": f"Order {order['order_id']} refund status: {order['refund_status']}.",
                            "hi": f"Order {order['order_id']} ka refund status: {order['refund_status']}.",
                        }[active_code]
                        return self._base_result(
                            conversation_id, state, refund, "REFUND_STATUS", "ORDER_ID",
                            REGEX_PATTERNS["ORDER_ID"], entities, "refund_status_checked", True,
                            order_details=details, language_result=language_result,
                        )

                    if action == "return":
                        eligible = is_return_eligible(order)
                        response = {
                            "en": f"{order['product_name']} eligibility: {'eligible' if eligible else 'not eligible'} for a demo return.",
                            "ta": f"{order['product_name']} return-ku {'eligible' if eligible else 'eligible illa'}.",
                            "kn": f"{order['product_name']} return-ge {'eligible' if eligible else 'eligible alla'}.",
                            "hi": f"{order['product_name']} return ke liye {'eligible hai' if eligible else 'eligible nahi hai'}.",
                        }[active_code]
                        return self._base_result(
                            conversation_id, state, response, "RETURN_POLICY", "ORDER_ID",
                            REGEX_PATTERNS["ORDER_ID"], entities, "return_eligibility_checked", eligible,
                            order_details=details, language_result=language_result,
                        )

                    if action == "address":
                        if order["order_status"] in {"Delivered", "Cancelled"}:
                            return self._base_result(
                                conversation_id, state,
                                f"The address cannot be changed for order {order['order_id']} because it is {order['order_status']}."
                                if active_code == "en" else (
                                    f"Order {order['order_id']} address maathuva mudiyathu." if active_code == "kn"
                                    else f"Order {order['order_id']} address badal nahi ho sakta." if active_code == "hi"
                                    else f"Order {order['order_id']} address maaththa mudiyathu."
                                ),
                                "ADDRESS_CHANGE", "ORDER_ID", REGEX_PATTERNS["ORDER_ID"],
                                entities, "address_change_unavailable", False, order_details=details,
                                language_result=language_result,
                            )
                        state.pending_address_order_id = str(order["order_id"])
                        state.pending_question = "delivery_address"
                        return self._base_result(
                            conversation_id, state,
                            f"Current address: {order['delivery_address']}. Please reply with the complete new address."
                            if active_code == "en" else (
                                f"Present address: {order['delivery_address']}. Pudhiya address-ai sollunga."
                                if active_code == "ta" else (
                                    f"Present address: {order['delivery_address']}. Hosa address heli."
                                    if active_code == "kn"
                                    else f"Current address: {order['delivery_address']}. Kripya naya poora address batayein."
                                )
                            ),
                            "ADDRESS_CHANGE", "ORDER_ID", REGEX_PATTERNS["ORDER_ID"],
                            entities, "awaiting_delivery_address", True, clarification_required=True,
                            order_details=details, language_result=language_result,
                        )

                    state.last_completed_action = "order_lookup"
                    return self._base_result(
                        conversation_id, state, _order_lookup(order, active_code),
                        "TRACK_ORDER" if action == "track" else "DELIVERY_TIME",
                        "ORDER_ID", REGEX_PATTERNS["ORDER_ID"],
                        entities, "order_lookup", True, order_details=details,
                        language_result=language_result,
                    )
                return self._base_result(
                    conversation_id, state, _invalid_id(active_code),
                    state.current_intent, "ORDER_ID", REGEX_PATTERNS["ORDER_ID"],
                    entities, "invalid_order_id", False, clarification_required=True,
                    language_result=language_result,
                )
            return self._base_result(
                conversation_id, state, _ask_id(active_code),
                state.current_intent, None, None,
                entities, "awaiting_order_id", True, clarification_required=True,
                language_result=language_result,
            )

        # Intent recognition after language detection.
        intent_result = recognize_question(normalized, LANGUAGE_NAMES[active_code])
        intent = intent_result["category"]
        pattern_name = intent_result["pattern_name"]
        matched_regex = intent_result["pattern"]

        # Direct order ID combined with intent.
        direct_order = entities["order_id"]
        if direct_order and intent in {"TRACK_ORDER", "DELIVERY_TIME", "DELIVERY_DELAY", "CANCEL_ORDER", "REFUND_STATUS", "RETURN_POLICY", "ADDRESS_CHANGE"}:
            order = lookup_order(direct_order)
            if order:
                state.extracted_order_id = str(order["order_id"])
                details = _order_details(order)
                if intent == "CANCEL_ORDER":
                    if is_cancellation_eligible(order):
                        state.pending_confirmation_order_id = str(order["order_id"])
                        return self._base_result(
                            conversation_id, state, f"{order['customer_name']} - {order['product_name']}. {_cancel_prompt(active_code)}",
                            intent, pattern_name, matched_regex, entities,
                            "awaiting_cancellation_confirmation", True, clarification_required=True,
                            order_details=details, language_result=language_result,
                        )
                    return self._base_result(
                        conversation_id, state,
                        {"en": f"This order cannot be cancelled because it is '{order['order_status']}'.",
                         "ta": f"Order '{order['order_status']}' state-la irukku, cancel panna mudiyathu.",
                         "kn": f"Order '{order['order_status']}' sthitiyalli ide, cancel maadalu aagalla.",
                         "hi": f"Order '{order['order_status']}' state mein hai, isliye cancel nahi ho sakta."}[active_code],
                        intent, pattern_name, matched_regex, entities,
                        "cancellation_unavailable", False, order_details=details,
                        language_result=language_result,
                    )
                if intent == "REFUND_STATUS":
                    return self._base_result(
                        conversation_id, state,
                        {"en": f"Refund status for order {order['order_id']}: {order['refund_status']}.",
                         "ta": f"Order {order['order_id']} refund status: {order['refund_status']}.",
                         "kn": f"Order {order['order_id']} refund status: {order['refund_status']}.",
                         "hi": f"Order {order['order_id']} ka refund status: {order['refund_status']}."}[active_code],
                        intent, pattern_name, matched_regex, entities,
                        "refund_status_checked", True, order_details=details,
                        language_result=language_result,
                    )
                if intent == "RETURN_POLICY":
                    eligible = is_return_eligible(order)
                    return self._base_result(
                        conversation_id, state,
                        {"en": f"{order['product_name']} is {'eligible' if eligible else 'not eligible'} for return.",
                         "ta": f"{order['product_name']} return-ku {'eligible' if eligible else 'eligible illa'}.",
                         "kn": f"{order['product_name']} return-ge {'eligible' if eligible else 'eligible alla'}.",
                         "hi": f"{order['product_name']} return ke liye {'eligible hai' if eligible else 'eligible nahi hai'}."}[active_code],
                        intent, pattern_name, matched_regex, entities,
                        "return_eligibility_checked", eligible, order_details=details,
                        language_result=language_result,
                    )
                return self._base_result(
                    conversation_id, state, _order_lookup(order, active_code),
                    intent, pattern_name, matched_regex, entities,
                    "order_lookup", True, order_details=details,
                    language_result=language_result,
                )

        # Reuse the active order for follow-up questions that do not repeat the order ID.
        if (
            state.extracted_order_id
            and intent in {
                "ORDER_STATUS", "TRACK_ORDER", "DELIVERY_TIME", "DELIVERY_DELAY",
                "REFUND_STATUS", "RETURN_POLICY", "ADDRESS_CHANGE", "CANCEL_ORDER",
            }
        ):
            order = lookup_order(state.extracted_order_id)
            if order:
                details = _order_details(order)
                if intent == "CANCEL_ORDER":
                    if is_cancellation_eligible(order):
                        state.pending_confirmation_order_id = str(order["order_id"])
                        return self._base_result(
                            conversation_id, state,
                            f"{order['customer_name']} - {order['product_name']}. {_cancel_prompt(active_code)}",
                            intent, pattern_name, matched_regex, entities,
                            "awaiting_cancellation_confirmation", True, clarification_required=True,
                            order_details=details, language_result=language_result,
                        )
                    return self._base_result(
                        conversation_id, state,
                        f"This order cannot be cancelled because it is '{order['order_status']}'.",
                        intent, pattern_name, matched_regex, entities,
                        "cancellation_unavailable", False, order_details=details,
                        language_result=language_result,
                    )
                if intent == "REFUND_STATUS":
                    return self._base_result(
                        conversation_id, state,
                        {"en": f"Refund status for order {order['order_id']}: {order['refund_status']}.",
                         "ta": f"Order {order['order_id']} refund status: {order['refund_status']}.",
                         "kn": f"Order {order['order_id']} refund status: {order['refund_status']}.",
                         "hi": f"Order {order['order_id']} ka refund status: {order['refund_status']}."}[active_code],
                        intent, pattern_name, matched_regex, entities,
                        "refund_status_checked", True, order_details=details,
                        language_result=language_result,
                    )
                if intent == "RETURN_POLICY":
                    eligible = is_return_eligible(order)
                    return self._base_result(
                        conversation_id, state,
                        f"{order['product_name']} is {'eligible' if eligible else 'not eligible'} for return.",
                        intent, pattern_name, matched_regex, entities,
                        "return_eligibility_checked", eligible, order_details=details,
                        language_result=language_result,
                    )
                return self._base_result(
                    conversation_id, state,
                    {"en": f"For order {order['order_id']}, status is {order['order_status']} and delivery date is {order['delivery_date']}.",
                     "ta": f"Order {order['order_id']} status: {order['order_status']}, delivery: {order['delivery_date']}.",
                     "kn": f"Order {order['order_id']} status: {order['order_status']}, delivery: {order['delivery_date']}.",
                     "hi": f"Order {order['order_id']} ka status {order['order_status']} hai aur delivery {order['delivery_date']} ko hai."}[active_code],
                    intent, pattern_name, matched_regex, entities,
                    "followup_order_lookup", True, order_details=details,
                    language_result=language_result,
                )

        # Follow-up order status using previous order.
        if state.extracted_order_id and not intent and re.search(r"\b(status|delivery|where\s+is\s+it)\b", lower):
            order = lookup_order(state.extracted_order_id)
            if order:
                return self._base_result(
                    conversation_id, state,
                    {"en": f"For order {order['order_id']}, status is {order['order_status']} and delivery date is {order['delivery_date']}.",
                     "ta": f"Order {order['order_id']} status: {order['order_status']}, delivery: {order['delivery_date']}.",
                     "kn": f"Order {order['order_id']} status: {order['order_status']}, delivery: {order['delivery_date']}.",
                     "hi": f"Order {order['order_id']} ka status {order['order_status']} hai aur delivery {order['delivery_date']} ko hai."}[active_code],
                    "DELIVERY_TIME", "ORDER_STATUS_FOLLOWUP", REGEX_PATTERNS["ORDER_STATUS_FOLLOWUP"],
                    entities, "followup_order_lookup", True, order_details=_order_details(order),
                    language_result=language_result,
                )

        if intent:
            state.current_intent = intent

        if intent in {"TRACK_ORDER", "DELIVERY_TIME", "DELIVERY_DELAY"}:
            state.pending_action = "delivery" if intent in {"DELIVERY_TIME", "DELIVERY_DELAY"} else "track"
            return self._base_result(
                conversation_id, state, _ask_id(active_code), intent,
                pattern_name, matched_regex, entities, "request_order_id", True,
                clarification_required=True, language_result=language_result,
            )
        if intent == "CANCEL_ORDER":
            state.pending_action = "cancel"
            return self._base_result(
                conversation_id, state, _ask_id(active_code), intent,
                pattern_name, matched_regex, entities,
                "request_order_id_for_cancellation", True, clarification_required=True,
                language_result=language_result,
            )
        if intent == "REFUND_STATUS":
            state.pending_action = "refund"
            return self._base_result(
                conversation_id, state, _ask_id(active_code), intent,
                pattern_name, matched_regex, entities,
                "request_order_id_for_refund", True, clarification_required=True,
                language_result=language_result,
            )
        if intent == "RETURN_POLICY":
            state.pending_action = "return"
            return self._base_result(
                conversation_id, state, _ask_id(active_code), intent,
                pattern_name, matched_regex, entities,
                "request_order_id_for_return", True, clarification_required=True,
                language_result=language_result,
            )
        if intent == "ADDRESS_CHANGE":
            state.pending_action = "address"
            return self._base_result(
                conversation_id, state, _ask_id(active_code), intent,
                pattern_name, matched_regex, entities,
                "request_order_id_for_address", True, clarification_required=True,
                language_result=language_result,
            )

        response = generate_response(intent, active_code)
        return self._base_result(
            conversation_id, state, response, intent,
            pattern_name, matched_regex, entities,
            "answer_faq" if intent else "unknown", intent is not None,
            language_result=language_result,
        )


def analyze_message(message: str) -> dict[str, object]:
    normalized = normalize_whitespace(message)
    language_result = detect_language_result(normalized)
    code = str(language_result["language"])
    language = LANGUAGE_NAMES[code]
    intent_result = recognize_question(normalized, language)
    entities = extract_entities(normalized)
    response = generate_response(intent_result["category"], code)
    return {
        "conversation_id": None,
        "response": response,
        "category": intent_result["category"],
        "detected_intent": intent_result["category"],
        "detected_language": language,
        "language": language,
        "language_code": code,
        "response_language": language,
        "language_detection": language_result,
        "pattern_name": intent_result["pattern_name"],
        "matched_regex": intent_result["pattern"],
        "extracted_entities": entities,
        "entities": entities,
        "conversation_state": {
            "detected_language": language,
            "detection_method": language_result["detection_method"],
        },
        "action_performed": "answer_faq",
        "success": intent_result["category"] is not None,
        "order_details": None,
        "clarification_required": False,
        "action": "answer_faq",
        "matched_pattern": intent_result["pattern"],
    }
