# Regex test cases

These are representative category-level cases from the test suite. “Actual matched category” and pattern refer to the current ordered registry. All category cases run case-insensitively; punctuation does not prevent a match. More exact positive/negative samples for every individual registered expression are in `app/agent/regex_patterns.py` (`REGEX_TEST_EXAMPLES`) and are parameterized by `tests/test_regex_patterns.py`.

| Input | Expected category | Actual matched category | Pattern used | Test result |
|---|---|---|---|---|
| `Hello there!` | `GREETING` | `GREETING` | `GREETING` | PASS |
| `  WHERE   IS MY order?! ` | `TRACK_ORDER` | `TRACK_ORDER` | `TRACK_ORDER` | PASS |
| `Order tracking?` | `TRACK_ORDER` | `TRACK_ORDER` | `TRACK_ORDER_VARIATION` | PASS |
| `When is my delivery?` | `DELIVERY_TIME` | `DELIVERY_TIME` | `DELIVERY_TIME` | PASS |
| `How soon will delivery arrive?` | `DELIVERY_TIME` | `DELIVERY_TIME` | `DELIVERY_TIME_VARIATION` | PASS |
| `Cancel my order, please.` | `CANCEL_ORDER` | `CANCEL_ORDER` | `CANCEL_ORDER` | PASS |
| `Can I return this item?` | `RETURN_POLICY` | `RETURN_POLICY` | `RETURN_POLICY` | PASS |
| `Where is my refund?` | `REFUND` | `REFUND` | `REFUND` | PASS |
| `Do you accept UPI?` | `PAYMENT_METHODS` | `PAYMENT_METHODS` | `PAYMENT_METHODS` | PASS |
| `My payment was unsuccessful!` | `PAYMENT_FAILURE` | `PAYMENT_FAILURE` | `PAYMENT_FAILURE` | PASS |
| `Please send my invoice.` | `INVOICE` | `INVOICE` | `INVOICE` | PASS |
| `Please update my address.` | `ADDRESS_CHANGE` | `ADDRESS_CHANGE` | `ADDRESS_CHANGE` | PASS |
| `Can I talk to customer care?` | `CONTACT_SUPPORT` | `CONTACT_SUPPORT` | `CONTACT_SUPPORT` | PASS |
| `Sign up for an account` | `CREATE_ACCOUNT` | `CREATE_ACCOUNT` | `CREATE_ACCOUNT` | PASS |
| `Please close my account.` | `DELETE_ACCOUNT` | `DELETE_ACCOUNT` | `DELETE_ACCOUNT` | PASS |
| `My package hasn't arrived.` | `DELIVERY_DELAY` | `DELIVERY_DELAY` | `DELIVERY_DELAY` | PASS |
| `How do I leave feedback?` | `PRODUCT_REVIEW` | `PRODUCT_REVIEW` | `PRODUCT_REVIEW_VARIATION` | PASS |
| `Unsubscribe me from the newsletter.` | `NEWSLETTER` | `NEWSLETTER` | `NEWSLETTER` | PASS |
| `I had a bad experience.` | `COMPLAINT` | `COMPLAINT` | `COMPLAINT` | PASS |
| `Thanks!` | `THANK_YOU` | `THANK_YOU` | `THANK_YOU` | PASS |
| `Cancel my order status` | `CANCEL_ORDER` | `CANCEL_ORDER` | `CANCEL_ORDER` | PASS (priority) |
| `What is the meaning of life?` | No match | No match | — | PASS (fallback) |
| `ORD-10001` while awaiting an ID | Order ID | Order ID accepted from JSON | `ORDER_ID` | PASS |
| `10001` while awaiting an ID | Order ID | `ORD10001` accepted from JSON | `NUMERIC_ORDER_ID` | PASS |
| `10001` when no ID is requested | No order ID | No order ID extracted | — | PASS |
| `ORD99999` while awaiting an ID | Invalid order | Not found; conversation continues awaiting ID | `ORDER_ID` | PASS |
| `user@example.com` | Email entity | `user@example.com` | `EMAIL` | PASS |
| `+91 9876543210` | Phone entity | `+91 9876543210` | `INDIAN_PHONE` | PASS |
| `cancel my order` then `ORD10001` then `yes` | Cancellation confirmation | Confirmation prompt then simulation-only confirmation | `CANCEL_ORDER`, `ORDER_ID`, `CONFIRMATION` | PASS |
| `cancel my order` then `ORD10001` then `no` | Cancellation decline | Simulation stopped; no order cancelled | `CANCEL_ORDER`, `ORDER_ID`, `DECLINE` | PASS |

Run from the project root:

```powershell
.\venv\Scripts\python.exe -m pip install -r backend\requirements.txt
.\venv\Scripts\python.exe -m pytest backend\tests -q
```
