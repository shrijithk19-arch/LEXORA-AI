# LEXORA AI regular-expression reference

The backend is rule-based: `regex` matching and lookup of local demo data are the only classification and extraction mechanisms. All runtime expressions are declared in `app/agent/regex_patterns.py`; no other project source contains an inline regex. Every expression is compiled with `re.IGNORECASE`. Question matching first collapses runs of whitespace and trims the ends.

There are **44 registered expressions**: 18 required question patterns, 18 additional phrasing variations, six required entity/normalization patterns, and two explicit cancellation-confirmation patterns. The original 18 expressions and six extraction expressions are retained exactly as specified. The additional variations make the same categories recognize common alternative wording; confirmation and decline are needed for the multi-turn cancellation flow. Category priority is implemented in `regex_faq_engine.py`: cancellation, payment failure and delivery delay take precedence over broader matching categories.

## Central inventory

| ID | Pattern name | Regex expression | Purpose |
|---:|---|---|---|
| 1 | `GREETING` | `\b(hi\|hello\|hey\|greetings)\b` | Recognize a greeting |
| 2 | `GREETING_VARIATION` | `\b(good\s+morning\|good\s+afternoon\|good\s+evening)\b` | Recognize time-of-day greetings |
| 3 | `TRACK_ORDER` | `\b(track\|tracking\|status)\b.*\border\b\|\bwhere\s+is\s+my\s+order\b` | Recognize order tracking/status questions |
| 4 | `TRACK_ORDER_VARIATION` | `\b(order\s+(status\|tracking)\|status\s+of\s+my\s+order)\b` | Recognize other order-status phrasing |
| 5 | `DELIVERY_TIME` | `\b(when\|how\s+long\|estimated)\b.*\b(delivery\|arrive\|reach)\b` | Recognize delivery-time questions |
| 6 | `DELIVERY_TIME_VARIATION` | `\b(what\s+time\|how\s+soon)\b.*\b(delivery\|arrive\|reach\|come)\b` | Recognize alternative arrival-time questions |
| 7 | `CANCEL_ORDER` | `\b(cancel\|cancellation)\b.*\border\b` | Recognize order cancellation requests |
| 8 | `CANCEL_ORDER_VARIATION` | `\b(cancel\|cancellation)\b.*\b(purchase\|my\s+order)\b` | Recognize cancellation phrasing using “purchase” |
| 9 | `RETURN_POLICY` | `\b(return\|exchange)\b.*\b(policy\|product\|item)\b` | Recognize return/exchange questions |
| 10 | `RETURN_POLICY_VARIATION` | `\b(can\s+i\s+)?(return\|exchange)\b.*\b(item\|product\|order)\b` | Recognize “can I return/exchange” questions |
| 11 | `REFUND` | `\b(refund\|money\s+back)\b` | Recognize refund requests |
| 12 | `REFUND_VARIATION` | `\b(where\|when\|status)\b.*\b(refund\|reimbursement)\b` | Recognize refund-status phrasing |
| 13 | `PAYMENT_METHODS` | `\b(payment\s+methods?\|upi\|credit\s+card\|debit\s+card)\b` | Recognize payment options |
| 14 | `PAYMENT_METHODS_VARIATION` | `\b(what\|which)\b.*\b(pay\|payment\|cards?\|wallets?)\b` | Recognize questions about accepted payment options |
| 15 | `PAYMENT_FAILURE` | `\b(payment\s+failed\|payment\s+unsuccessful\|money\s+deducted)\b` | Recognize failed/deducted payment reports |
| 16 | `PAYMENT_FAILURE_VARIATION` | `\b(payment\|transaction)\b.*\b(fail\|declin\|not\s+go\s+through)\w*\b` | Recognize other failed-payment wording |
| 17 | `INVOICE` | `\b(invoice\|bill\|receipt)\b` | Recognize invoice/receipt questions |
| 18 | `INVOICE_VARIATION` | `\b(download\|get\|send)\b.*\b(invoice\|bill\|receipt)\b` | Recognize invoice retrieval requests |
| 19 | `ADDRESS_CHANGE` | `\b(change\|update\|modify)\b.*\b(address)\b` | Recognize address-change questions |
| 20 | `ADDRESS_CHANGE_VARIATION` | `\b(edit\|correct)\b.*\b(delivery\s+)?address\b` | Recognize address-editing phrasing |
| 21 | `CONTACT_SUPPORT` | `\b(contact\|speak\|talk)\b.*\b(support\|agent\|customer\s+care)\b` | Recognize support-contact requests |
| 22 | `CONTACT_SUPPORT_VARIATION` | `\b(human\|real)\s+(agent\|person\|support)\b` | Recognize requests for a human |
| 23 | `CREATE_ACCOUNT` | `\b(create\|register\|sign\s+up)\b.*\b(account)\b` | Recognize account creation questions |
| 24 | `CREATE_ACCOUNT_VARIATION` | `\b(open\|make)\b.*\b(account\|profile)\b` | Recognize alternative account-creation wording |
| 25 | `DELETE_ACCOUNT` | `\b(delete\|remove\|close)\b.*\b(account)\b` | Recognize account deletion requests |
| 26 | `DELETE_ACCOUNT_VARIATION` | `\b(deactivate\|erase)\b.*\b(account\|profile)\b` | Recognize account deactivation/deletion wording |
| 27 | `DELIVERY_DELAY` | `\b(delayed\|late\|hasn.t\s+arrived\|not\s+delivered)\b` | Recognize late or missing deliveries |
| 28 | `DELIVERY_DELAY_VARIATION` | `\b(still\s+waiting\|delivery\s+delay\|overdue)\b` | Recognize other delivery-delay wording |
| 29 | `PRODUCT_REVIEW` | `\b(review\|rate\|rating)\b` | Recognize review/rating questions |
| 30 | `PRODUCT_REVIEW_VARIATION` | `\b(leave\|write\|submit)\b.*\b(feedback\|review)\b` | Recognize review submission requests |
| 31 | `NEWSLETTER` | `\b(newsletter\|unsubscribe\|promotional\s+emails?)\b` | Recognize newsletter and unsubscribe requests |
| 32 | `NEWSLETTER_VARIATION` | `\b(stop\|opt\s+out)\b.*\b(marketing\|offers?\|emails?)\b` | Recognize marketing opt-out wording |
| 33 | `COMPLAINT` | `\b(complaint\|complain\|unhappy\|bad\s+experience)\b` | Recognize complaints |
| 34 | `COMPLAINT_VARIATION` | `\b(not\s+satisfied\|poor\s+service\|raise\s+a\s+concern)\b` | Recognize dissatisfaction phrasing |
| 35 | `THANK_YOU` | `\b(thank\s+you\|thanks\|appreciate\s+it)\b` | Recognize thanks |
| 36 | `THANK_YOU_VARIATION` | `\b(many\s+thanks\|much\s+appreciated)\b` | Recognize alternative thanks |
| 37 | `ORDER_ID` | `\bORD[- ]?\d{4,10}\b` | Extract an ORD-prefixed order ID |
| 38 | `NUMERIC_ORDER_ID` | `(?<!\d)\d{4,10}(?!\d)` | Extract a numeric order ID only while one is expected |
| 39 | `EMAIL` | `\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}\b` | Extract an email address |
| 40 | `INDIAN_PHONE` | `(?<!\d)(?:\+91[- ]?)?[6-9]\d{9}(?!\d)` | Extract an Indian mobile number |
| 41 | `WHITESPACE` | `\s+` | Collapse whitespace before intent matching |
| 42 | `ORDER_ID_NORMALIZATION` | `[- ]` | Remove hyphens and spaces from IDs before JSON lookup |
| 43 | `CONFIRMATION` | `(?i)(yes\|yeah\|yep\|confirm\|confirmed\|do it\|proceed)[.! ]*` | Recognize explicit cancellation confirmation |
| 44 | `DECLINE` | `(?i)(no\|nope\|don't\|do not\|cancel that)[.! ]*` | Recognize cancellation refusal |

## Pattern reference

The following reference applies to every row in the inventory. In each entry, the regex spelling is exact; symbols are explained by the glossary below. Python calls are made on compiled expressions (`re.compile(expression, re.IGNORECASE)`), so `.search`, `.fullmatch`, and `.sub` are the corresponding `re.search`, `re.fullmatch`, and `re.sub` operations.

### Question recognition

Question expressions are called from `app/agent/regex_faq_engine.py:recognize_question` using compiled `.search` after `normalize_whitespace`. There is no anchoring at the beginning/end for question patterns; ordinary punctuation around a matching phrase is therefore accepted. Matching is case-insensitive.

| Name | Exact expression | Detects | Symbols used and meaning | Three matches | Two non-matches | Python call | Limitations |
|---|---|---|---|---|---|---|---|
| `GREETING` | `\b(hi\|hello\|hey\|greetings)\b` | Greetings | `\b` word boundary; `()` alternatives group; `\|` means OR | `Hi!`, `hello`, `hey there` | `high`, `goodbye` | compiled `.search` | Does not recognize greetings not listed here. |
| `GREETING_VARIATION` | `\b(good\s+morning\|good\s+afternoon\|good\s+evening)\b` | Time-based greetings | `\b` boundary; `()` group; `\|` OR; `\s+` one or more whitespace characters | `Good morning`, `good afternoon!`, `good evening` | `good night`, `hello` | compiled `.search` | Only the three listed times are included. |
| `TRACK_ORDER` | `\b(track\|tracking\|status)\b.*\border\b\|\bwhere\s+is\s+my\s+order\b` | Order tracking/status | `\b` boundary; `()` group; `\|` OR; `.*` zero or more characters; `\s+` one or more whitespace characters | `track my order`, `status check for the order`, `Where is my order?` | `cancel my order`, `track my package` | compiled `.search` | First branch requires an order word after track/status; “track my package” is not recognized. |
| `TRACK_ORDER_VARIATION` | `\b(order\s+(status\|tracking)\|status\s+of\s+my\s+order)\b` | Alternate order-status wording | `\b` boundary; `()` alternatives group; `\|` OR; `\s+` one or more whitespace characters | `order status`, `order tracking`, `status of my order` | `order cancellation`, `where is my parcel` | compiled `.search` | Only the listed phrase structures are covered. |
| `DELIVERY_TIME` | `\b(when\|how\s+long\|estimated)\b.*\b(delivery\|arrive\|reach)\b` | Delivery-time requests | `\b` boundary; `()` alternatives groups; `\|` OR; `\s+` whitespace; `.*` any intervening characters | `when is delivery`, `how long until delivery`, `estimated time to reach` | `delivery status`, `when is my order` | compiled `.search` | Verb forms such as “arrives” are not included by the exact `arrive` alternative. |
| `DELIVERY_TIME_VARIATION` | `\b(what\s+time\|how\s+soon)\b.*\b(delivery\|arrive\|reach\|come)\b` | Other arrival-time questions | `\b` boundary; `()` groups; `\|` OR; `\s+` whitespace; `.*` intervening text | `what time is delivery`, `how soon will it arrive`, `what time will it come` | `delivery tomorrow`, `how is delivery` | compiled `.search` | Only the listed question starts and verbs are covered. |
| `CANCEL_ORDER` | `\b(cancel\|cancellation)\b.*\border\b` | Cancellation of an order | `\b` boundary; `()` alternatives group; `\|` OR; `.*` intervening text | `cancel my order`, `cancellation for order`, `please cancel order` | `track my order`, `cancel my account` | compiled `.search` | Requires the literal word “order”; confirmation is handled separately. |
| `CANCEL_ORDER_VARIATION` | `\b(cancel\|cancellation)\b.*\b(purchase\|my\s+order)\b` | Cancellation using purchase wording | `\b` boundary; `()` groups; `\|` OR; `.*` intervening text; `\s+` whitespace | `cancel purchase`, `cancel my order`, `cancellation of my order` | `cancel account`, `cancel subscription` | compiled `.search` | Does not cover every purchase/cancel sentence structure. |
| `RETURN_POLICY` | `\b(return\|exchange)\b.*\b(policy\|product\|item)\b` | Return/exchange policy or item question | `\b` boundary; `()` groups; `\|` OR; `.*` intervening text | `return policy`, `exchange product`, `return my item` | `return my money`, `exchange rate` | compiled `.search` | Requires a return/exchange term and a policy/product/item term. |
| `RETURN_POLICY_VARIATION` | `\b(can\s+i\s+)?(return\|exchange)\b.*\b(item\|product\|order)\b` | “Can I return/exchange” questions | `\b` boundary; `()` groups; `\|` OR; `?` optional group; `\s+` whitespace; `.*` intervening text | `can I return this item`, `exchange product`, `return order` | `refund policy`, `return address` | compiled `.search` | Optional “can I” is the only question lead-in explicitly included. |
| `REFUND` | `\b(refund\|money\s+back)\b` | Refund requests/status questions | `\b` boundary; `()` alternatives group; `\|` OR; `\s+` whitespace | `refund`, `refund status`, `money back` | `refundal`, `money returned` | compiled `.search` | Broad by design: any standalone “refund” mention matches. |
| `REFUND_VARIATION` | `\b(where\|when\|status)\b.*\b(refund\|reimbursement)\b` | Refund-status questions | `\b` boundary; `()` groups; `\|` OR; `.*` intervening text | `where is refund`, `when refund`, `status of reimbursement` | `where is my order`, `refund policy` | compiled `.search` | The primary REFUND pattern has priority within this category and will often match first. |
| `PAYMENT_METHODS` | `\b(payment\s+methods?\|upi\|credit\s+card\|debit\s+card)\b` | Accepted payment methods | `\b` boundary; `()` alternatives group; `\|` OR; `\s+` whitespace; `?` optional `s` | `payment method`, `UPI`, `credit card` | `payment failed`, `cash on delivery` | compiled `.search` | Does not list every possible wallet or payment provider. |
| `PAYMENT_METHODS_VARIATION` | `\b(what\|which)\b.*\b(pay\|payment\|cards?\|wallets?)\b` | Other accepted-payment questions | `\b` boundary; `()` groups; `\|` OR; `.*` intervening text; `?` optional plural letter | `what can I pay with`, `which cards do you take`, `what wallets are accepted` | `payment failed`, `which delivery option` | compiled `.search` | Requires a “what/which” lead-in and a listed payment term. |
| `PAYMENT_FAILURE` | `\b(payment\s+failed\|payment\s+unsuccessful\|money\s+deducted)\b` | Failed payment or money deducted | `\b` boundary; `()` alternatives group; `\|` OR; `\s+` whitespace | `payment failed`, `payment unsuccessful`, `money deducted` | `payment methods`, `payment pending` | compiled `.search` | Does not match every bank/provider-specific error phrase. |
| `PAYMENT_FAILURE_VARIATION` | `\b(payment\|transaction)\b.*\b(fail\|declin\|not\s+go\s+through)\w*\b` | Other failed-payment wording | `\b` boundary; `()` groups; `\|` OR; `.*` intervening text; `\s+` whitespace; `\w*` zero or more word characters | `payment failed`, `transaction declined`, `payment did not go through` | `payment methods`, `transaction complete` | compiled `.search` | Matches only the listed stems/phrases; surrounding details are not interpreted. |
| `INVOICE` | `\b(invoice\|bill\|receipt)\b` | Invoice, bill, or receipt | `\b` boundary; `()` alternatives group; `\|` OR | `invoice please`, `bill for order`, `receipt` | `invoiceable`, `billing address` | compiled `.search` | Word mentions match even without a request to retrieve a document. |
| `INVOICE_VARIATION` | `\b(download\|get\|send)\b.*\b(invoice\|bill\|receipt)\b` | Invoice retrieval requests | `\b` boundary; `()` groups; `\|` OR; `.*` intervening text | `download invoice`, `get receipt`, `send the bill` | `download my order`, `invoice policy` | compiled `.search` | Covers only the listed verbs and document nouns. |
| `ADDRESS_CHANGE` | `\b(change\|update\|modify)\b.*\b(address)\b` | Change/update/modify address | `\b` boundary; `()` group; `\|` OR; `.*` intervening text | `change address`, `update my address`, `modify delivery address` | `address book`, `change payment` | compiled `.search` | Recognizes intent only; this demo does not perform address edits. |
| `ADDRESS_CHANGE_VARIATION` | `\b(edit\|correct)\b.*\b(delivery\s+)?address\b` | Edit/correct address | `\b` boundary; `()` groups; `\|` OR; `.*` intervening text; `\s+` whitespace; `?` optional delivery phrase | `edit my address`, `correct delivery address`, `edit delivery address` | `address book`, `correct payment` | compiled `.search` | Does not update stored address data. |
| `CONTACT_SUPPORT` | `\b(contact\|speak\|talk)\b.*\b(support\|agent\|customer\s+care)\b` | Contact/speak to support | `\b` boundary; `()` groups; `\|` OR; `.*` intervening text; `\s+` whitespace | `contact support`, `speak to an agent`, `talk to customer care` | `support hours`, `contact us` | compiled `.search` | Only a request verb combined with one of the listed recipients matches. |
| `CONTACT_SUPPORT_VARIATION` | `\b(human\|real)\s+(agent\|person\|support)\b` | Human-agent requests | `\b` boundary; `()` groups; `\|` OR; `\s+` whitespace | `human agent`, `real person`, `real support` | `human resources`, `support hours` | compiled `.search` | Covers only these adjective + recipient combinations. |
| `CREATE_ACCOUNT` | `\b(create\|register\|sign\s+up)\b.*\b(account)\b` | Account creation | `\b` boundary; `()` groups; `\|` OR; `\s+` whitespace; `.*` intervening text | `create account`, `register account`, `sign up for an account` | `create order`, `register complaint` | compiled `.search` | Requires an account-creation verb and “account.” |
| `CREATE_ACCOUNT_VARIATION` | `\b(open\|make)\b.*\b(account\|profile)\b` | Alternative account creation | `\b` boundary; `()` groups; `\|` OR; `.*` intervening text | `open an account`, `make account`, `make a profile` | `open order`, `account settings` | compiled `.search` | Does not cover every sign-up instruction. |
| `DELETE_ACCOUNT` | `\b(delete\|remove\|close)\b.*\b(account)\b` | Account deletion/closure | `\b` boundary; `()` group; `\|` OR; `.*` intervening text | `delete account`, `remove my account`, `close account` | `delete order`, `remove item` | compiled `.search` | Recognizes intent; does not delete accounts. |
| `DELETE_ACCOUNT_VARIATION` | `\b(deactivate\|erase)\b.*\b(account\|profile)\b` | Account deactivation/deletion | `\b` boundary; `()` groups; `\|` OR; `.*` intervening text | `deactivate account`, `erase my profile`, `deactivate profile` | `deactivate order`, `erase data` | compiled `.search` | Does not cover every account-removal phrase. |
| `DELIVERY_DELAY` | `\b(delayed\|late\|hasn.t\s+arrived\|not\s+delivered)\b` | Late or undelivered order | `\b` boundary; `()` alternatives group; `\|` OR; `.` any character (apostrophe wildcard in `hasn.t`); `\s+` whitespace | `delayed`, `delivery is late`, `it hasn't arrived` | `delivery time`, `payment pending` | compiled `.search` | `hasn.t` intentionally follows the supplied expression and the dot can match any one character. |
| `DELIVERY_DELAY_VARIATION` | `\b(still\s+waiting\|delivery\s+delay\|overdue)\b` | Other delivery-delay wording | `\b` boundary; `()` group; `\|` OR; `\s+` whitespace | `still waiting`, `delivery delay`, `parcel overdue` | `waiting for refund`, `delivery estimate` | compiled `.search` | Does not establish which order is delayed; follow-up ID lookup is required. |
| `PRODUCT_REVIEW` | `\b(review\|rate\|rating)\b` | Product review/rating intent | `\b` boundary; `()` alternatives group; `\|` OR | `review`, `rate this product`, `rating` | `reviewer`, `product return` | compiled `.search` | A bare “review” matches regardless of whether a product is specified. |
| `PRODUCT_REVIEW_VARIATION` | `\b(leave\|write\|submit)\b.*\b(feedback\|review)\b` | Review submission requests | `\b` boundary; `()` groups; `\|` OR; `.*` intervening text | `leave feedback`, `write a review`, `submit review` | `leave the product`, `submit order` | compiled `.search` | Covers only the listed action and target words. |
| `NEWSLETTER` | `\b(newsletter\|unsubscribe\|promotional\s+emails?)\b` | Newsletter/unsubscribe requests | `\b` boundary; `()` group; `\|` OR; `\s+` whitespace; `?` optional final `s` | `newsletter`, `unsubscribe me`, `promotional email` | `letter delivery`, `email address` | compiled `.search` | No subscription preference is changed in this demo. |
| `NEWSLETTER_VARIATION` | `\b(stop\|opt\s+out)\b.*\b(marketing\|offers?\|emails?)\b` | Marketing-email opt-out requests | `\b` boundary; `()` groups; `\|` OR; `\s+` whitespace; `.*` intervening text; `?` optional plural `s` | `stop marketing emails`, `opt out of offers`, `stop emails` | `stop delivery`, `email receipt` | compiled `.search` | Does not actually unsubscribe a customer. |
| `COMPLAINT` | `\b(complaint\|complain\|unhappy\|bad\s+experience)\b` | Complaint/dissatisfaction | `\b` boundary; `()` group; `\|` OR; `\s+` whitespace | `I have a complaint`, `I want to complain`, `bad experience` | `policy issue`, `explain this` | compiled `.search` | Broad category; a complaint mention can match without describing a problem. |
| `COMPLAINT_VARIATION` | `\b(not\s+satisfied\|poor\s+service\|raise\s+a\s+concern)\b` | Other dissatisfaction wording | `\b` boundary; `()` alternatives group; `\|` OR; `\s+` whitespace | `not satisfied`, `poor service`, `raise a concern` | `satisfied`, `concerned about delivery` | compiled `.search` | Only the exact listed phrase families are recognized. |
| `THANK_YOU` | `\b(thank\s+you\|thanks\|appreciate\s+it)\b` | Thank-you message | `\b` boundary; `()` alternatives group; `\|` OR; `\s+` whitespace | `thank you`, `thanks!`, `I appreciate it` | `thanksgiving`, `thankful` | compiled `.search` | “Appreciate” needs the following word “it.” |
| `THANK_YOU_VARIATION` | `\b(many\s+thanks\|much\s+appreciated)\b` | Alternative thanks | `\b` boundary; `()` group; `\|` OR; `\s+` whitespace | `many thanks`, `much appreciated`, `Many Thanks!` | `thankful`, `appreciate your order` | compiled `.search` | Other expressions of gratitude are not included. |

### Entity extraction and dialogue control

| Name | Exact expression | Where/function | Detects | Symbols used and meaning | Three matches | Two non-matches | Python call | Limitations |
|---|---|---|---|---|---|---|---|---|
| `ORDER_ID` | `\bORD[- ]?\d{4,10}\b` | `entity_extractor.extract_entities` | ORD-prefixed order ID | `\b` boundary; literal `ORD`; `[- ]` hyphen or space; `?` optional; `\d` digit; `{4,10}` between 4 and 10 repetitions | `ORD1234`, `ord-12345`, `ORD 123456` | `ORD123`, `ORDER12345` | compiled `.search` | Prefix is required; a numeric-only ID is not extracted unless expected in dialogue. |
| `NUMERIC_ORDER_ID` | `(?<!\d)\d{4,10}(?!\d)` | `entity_extractor.extract_entities` | Numeric-only order ID when awaited | `(?<!\d)` negative lookbehind; `\d` digit; `{4,10}` repetition range; `(?!\d)` negative lookahead | `1234`, `12345`, `9876543210` | `123`, `12345678901` | compiled `.search` | Call site gates this pattern on `expecting_order_id=True`; digits are not otherwise treated as order IDs. |
| `EMAIL` | `\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}\b` | `entity_extractor.extract_entities` | Email-shaped text | `\b` boundary; `[]` character set; `A-Z`/`a-z`/`0-9` ranges; `._%+-` literal allowed characters; `+` one or more; `@` literal at-sign; `\.` literal dot; `{2,}` at least two letters | `a.b+tag@example.co`, `user@example.com`, `x_1@my-domain.org` | `user@localhost`, `user@example.c` | compiled `.search` | Practical format check only; it does not verify that an address exists or is deliverable. |
| `INDIAN_PHONE` | `(?<!\d)(?:\+91[- ]?)?[6-9]\d{9}(?!\d)` | `entity_extractor.extract_entities` | Indian mobile-number shape | `(?<!\d)` negative lookbehind; `(?:...)` non-capturing group; `?` optional; `\+` literal plus; `[- ]` hyphen/space; `[6-9]` first-digit range; `\d{9}` nine digits; `(?!\d)` negative lookahead | `9876543210`, `+91 9876543210`, `+91-9876543210` | `5876543210`, `1234567890` | compiled `.search` | Checks number shape only, not ownership or validity with a carrier. |
| `WHITESPACE` | `\s+` | `regex_faq_engine.normalize_whitespace` | One or more whitespace characters | `\s` whitespace; `+` one or more | `a b`, `a<TAB>b`, `a<NEWLINE>b` | `ab`, `a` | compiled `.sub(" ", text)` | Normalization preserves punctuation and does not normalize Unicode punctuation. |
| `ORDER_ID_NORMALIZATION` | `[- ]` | `order_lookup.normalize_order_id` | Separators removed from order IDs | `[]` character set; `-` hyphen; space | `ORD-1234`, `ORD 1234`, `-` | `ORD1234`, `1234` | compiled `.sub("", order_id)` | Only hyphens and spaces are removed; the result is uppercased separately. |
| `CONFIRMATION` | `(?i)(yes\|yeah\|yep\|confirm\|confirmed\|do it\|proceed)[.! ]*` | `dialogue_manager.DialogueManager._pending_reply` | Explicit confirmation while cancellation is pending | `(?i)` case-insensitive flag; `()` alternatives group; `\|` OR; `[.! ]` punctuation/space set; `*` zero or more | `yes`, `confirm!`, `do it` | `yesterday`, `not yet` | compiled `.fullmatch` | Only accepted while waiting for cancellation confirmation; phrase list is intentionally finite. |
| `DECLINE` | `(?i)(no\|nope\|don't\|do not\|cancel that)[.! ]*` | `dialogue_manager.DialogueManager._pending_reply` | Explicit refusal while cancellation is pending | `(?i)` case-insensitive flag; `()` alternatives group; `\|` OR; `[.! ]` punctuation/space set; `*` zero or more | `no`, `nope!`, `do not` | `nobody`, `not now` | compiled `.fullmatch` | Only accepted while waiting for cancellation confirmation; phrase list is intentionally finite. |

\* `COMPLAINT` intentionally matches the word “complaint” even in a neutral phrase such as “complaint policy”; this is a known keyword-classifier limitation.

## Symbol glossary

This glossary explains every regex metacharacter used in the registry. Literal letters and punctuation not listed as metacharacters match themselves. `re.IGNORECASE` also makes literal letters case-insensitive.

| Symbol | Meaning |
|---|---|
| `\b` | Word boundary: position between a word character and a non-word character, or a string edge. |
| `\s` | Whitespace character (spaces, tabs, line breaks, and related Unicode whitespace). |
| `\d` | Decimal digit. |
| `\w` | Word character (letters, digits, or underscore). |
| `.` | Any character other than newline by default. In `hasn.t`, it matches the apostrophe in “hasn't” but is not restricted to an apostrophe. |
| `*` | Zero or more repetitions of the preceding token. |
| `+` | One or more repetitions of the preceding token. |
| `?` | Zero or one repetition of the preceding token; makes it optional. |
| `{4,10}` | Repetition range: at least four and at most ten preceding tokens. `{2,}` means two or more. |
| `[]` | Character set; matches one character from the listed set/range. |
| `()` | Grouping; alternatives inside a group share the same position in the expression. |
| `(?:...)` | Non-capturing group; groups expression structure without capturing a result. |
| `\|` | Alternation, meaning “or.” |
| `\.` | Literal period; the backslash removes the special “any character” meaning of `.`. |
| `\+` | Literal plus sign. |
| `[- ]` | Character set containing a hyphen and a space. |
| `(?<!...)` | Negative lookbehind: the preceding characters must not match the inner expression. |
| `(?!...)` | Negative lookahead: the following characters must not match the inner expression. |
| `(?i)` | Inline case-insensitive flag. The registry also compiles all expressions with `re.IGNORECASE`. |
| `^`, `$` | Not used in any registered expression. They denote start/end anchors in Python regex syntax. |

## Use and behavior notes

- Question pattern execution and priority: `app/agent/regex_faq_engine.py`, `normalize_whitespace` and `recognize_question`.
- Entity extraction: `app/agent/entity_extractor.py`, `extract_entities`.
- Order-ID separator normalization and JSON comparison: `app/agent/order_lookup.py`, `normalize_order_id` and `lookup_order`.
- Confirmation/decline: `app/agent/dialogue_manager.py`, `DialogueManager._pending_reply`.
- All registered expressions have positive and negative examples exercised by `tests/test_regex_patterns.py`.
- Numeric IDs are only matched in a turn where the dialogue manager is explicitly awaiting an order ID. Every accepted ID is then checked against `app/data/orders.json`; unknown IDs are not treated as orders.
- This is a fixed-phrase regex classifier, not semantic language understanding. Novel wording may fall back or be assigned to an overly broad keyword category.
