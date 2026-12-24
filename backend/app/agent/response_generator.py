LANGUAGE_NAMES = {"en": "English", "ta": "Tamil", "kn": "Kannada", "hi": "Hindi"}
LANGUAGE_ALIASES = {
    "english": "en", "en": "en", "tamil": "ta", "ta": "ta",
    "kannada": "kn", "kn": "kn", "hindi": "hi", "hi": "hi",
}

FALLBACK_RESPONSE = {
    "en": "I'd be happy to help with that. Could you add a little more detail, or tell me whether it is about an order, delivery, refund, payment, or account?",
    "ta": "Adhukku naan help panniren. Konjam details sollunga, illana order, delivery, refund, payment, account-ndra topics-il edhu pathi kelkireenga-nu sollunga.",
    "kn": "Adakke naan sahaya maaduttene. Swalpa vivara kodi, athava order, delivery, refund, payment, account yavadhaadaru visayavannu heli.",
    "hi": "Main ismein madad kar sakta hoon. Kripya thoda aur detail dein, ya batayein ki sawal order, delivery, refund, payment ya account ke baare mein hai.",
}

RESPONSES: dict[str, dict[str, str]] = {
    "ORDER_STATUS": {
        "en": "I can check the current status of your order. Please share your order ID.",
        "ta": "Ungal order-in ippo irukra status check pannalam. Order ID sollunga.",
        "kn": "Nimma order inna current status check maadabahudu. Order ID heli.",
        "hi": "Main aapke order ka current status check kar sakta hoon. Kripya order ID batayein.",
    },
    "GREETING": {
        "en": "Hello! Welcome to LEXORA Customer Care. How can I help you today?",
        "ta": "Vanakkam! LEXORA Customer Care-ku varaverkiren. Ungalukku enna udhavi venum?",
        "kn": "Namaskara! LEXORA Customer Care-ge swagatha. Nimage enu sahaya beku?",
        "hi": "Namaste! LEXORA Customer Care mein aapka swagat hai. Main aapki kya madad kar sakta hoon?",
    },
    "TRACK_ORDER": {
        "en": "Please provide your order ID so I can check your order.",
        "ta": "Ungal order ID-ai sollunga. Naan unga order status check panren.",
        "kn": "Dayavittu nimma order ID heli. Naanu nimma order status check maaduttene.",
        "hi": "Kripya apna order ID batayein. Main aapka order status check karunga.",
    },
    "DELIVERY_TIME": {
        "en": "Please share your order ID and I can check the delivery estimate.",
        "ta": "Ungal order ID-ai sollunga. Naan delivery estimate check panren.",
        "kn": "Dayavittu nimma order ID heli. Delivery estimate check maaduttene.",
        "hi": "Apna order ID batayein. Main delivery estimate check karunga.",
    },
    "CANCEL_ORDER": {
        "en": "Please provide your order ID to continue with cancellation.",
        "ta": "Cancellation continue panna ungala order ID sollunga.",
        "kn": "Cancellation mugisalu nimma order ID heli.",
        "hi": "Cancellation aage badhane ke liye apna order ID batayein.",
    },
    "RETURN_POLICY": {
        "en": "Unused items may be eligible for return within 30 days of delivery. Please provide your order ID to check.",
        "ta": "Delivery mudinja 30 naalula unused item-a return panna mudiyum. Order ID sollunga.",
        "kn": "Delivery aada 30 dinagala olage use maadada vastu return eligibility irabahudu. Order ID heli.",
        "hi": "Delivery ke 30 din ke andar unused item return ho sakta hai. Jaanna ke liye order ID batayein.",
    },
    "REFUND_STATUS": {
        "en": "Please share your order ID so I can check your refund.",
        "ta": "Ungal refund status check panna order ID-ai sollunga.",
        "kn": "Nimma refund status check maadalu order ID heli.",
        "hi": "Refund status check karne ke liye apna order ID batayein.",
    },
    "PAYMENT_METHODS": {
        "en": "We support UPI, credit cards, and debit cards.",
        "ta": "UPI, credit card, debit card options irukku.",
        "kn": "UPI, credit card, debit card options ive.",
        "hi": "UPI, credit card aur debit card available hain.",
    },
    "PAYMENT_FAILURE": {
        "en": "Sorry the payment failed. If money was deducted, check with your bank and contact support if it is not reversed.",
        "ta": "Payment fail aayirukku. Panam deduct aanaal bank-a check pannunga.",
        "kn": "Payment fail aagide. Hana kadime aagidre bank nalli check madi.",
        "hi": "Payment fail ho gaya. Agar paise kat gaye hain, bank se check karein.",
    },
    "INVOICE": {
        "en": "I can help with your invoice. Please provide your order ID.",
        "ta": "Ungal invoice-ku order ID-ai sollunga.",
        "kn": "Nimma invoice bagge order ID heli.",
        "hi": "Invoice ke liye apna order ID batayein.",
    },
    "ADDRESS_CHANGE": {
        "en": "Please provide your order ID before I can check whether the address can be changed.",
        "ta": "Address change panna mudiyuma check panna order ID sollunga.",
        "kn": "Address change aaguttada check maadalu order ID heli.",
        "hi": "Address change ho sakta hai ya nahi, jaanna ke liye order ID batayein.",
    },
    "CONTACT_SUPPORT": {
        "en": "You can contact support at support@example.com or +91 9876543210.",
        "ta": "Support-ai support@example.com allathu +91 9876543210-ku contact pannalam.",
        "kn": "Support-ge support@example.com athava +91 9876543210-ge sampark maadi.",
        "hi": "Support se support@example.com ya +91 9876543210 par sampark karein.",
    },
    "CREATE_ACCOUNT": {
        "en": "Choose Sign up, enter your email and a password to create an account.",
        "ta": "Sign up select panni email password enter pannunga.",
        "kn": "Sign up select maadi email mattu password enter madi.",
        "hi": "Sign up chuniye aur email aur password enter karke account banayein.",
    },
    "DELETE_ACCOUNT": {
        "en": "Account deletion requires verification. Please contact support@example.com.",
        "ta": "Account delete panna verification venum. support@example.com-ku contact pannunga.",
        "kn": "Account delete maadalu verification beku. support@example.com-ge contact madi.",
        "hi": "Account delete karne ke liye verification zaroori hai. support@example.com par sampark karein.",
    },
    "DELIVERY_DELAY": {
        "en": "I'm sorry your delivery is late. Please share your order ID so I can check it.",
        "ta": "Ungal delivery late aagirukku. Order ID sollunga.",
        "kn": "Nimma delivery late aagide. Order ID heli.",
        "hi": "Mujhe afsos hai ki delivery late hai. Kripya order ID batayein.",
    },
    "PRODUCT_REVIEW": {
        "en": "You can leave a rating and review from the product page after purchase.",
        "ta": "Purchase mudinjadhum product page-la rating review podalam.",
        "kn": "Purchase aada mele product page nalli rating mattu review heli.",
        "hi": "Purchase ke baad product page par rating aur review dein.",
    },
    "NEWSLETTER": {
        "en": "Use the unsubscribe link at the bottom of a promotional email.",
        "ta": "Promotional email-kku kela unsubscribe link-a use pannunga.",
        "kn": "Promotional email olagina unsubscribe link use madi.",
        "hi": "Promotional email ke neeche unsubscribe link ka upyog karein.",
    },
    "COMPLAINT": {
        "en": "I'm sorry about your experience. Please describe the issue or contact support@example.com.",
        "ta": "Ungal experience romba disappointed. Problem-a sollunga allathu support contact pannunga.",
        "kn": "Nimma experience bagge kshamisi. Samasyeya vivarisi athava support-ge contact madi.",
        "hi": "Is anubhav ke liye mujhe afsos hai. Samasya batayein ya support se sampark karein.",
    },
    "THANK_YOU": {
        "en": "You're welcome! I'm happy to help.",
        "ta": "Ungal viruppam! Vera ethu udhavi venuma?",
        "kn": "Swagata! Innenu sahaya beku?",
        "hi": "Aapka swagat hai! Kya main aur madad kar sakta hoon?",
    },
    "GOODBYE": {
        "en": "Goodbye! If you need anything else, LEXORA will be here.",
        "ta": "Poi varugiren! Vera udhavi venumna, LEXORA irukkum.",
        "kn": "Hogi bartini! Innenu sahaya bekadre LEXORA irutte.",
        "hi": "Alvida! Agar aur madad chahiye ho, LEXORA yahin hoga.",
    },
}

FAQ_ANSWERS = {category: templates["en"] for category, templates in RESPONSES.items()}


def language_code(language: str | None) -> str:
    if not language:
        return "en"
    return LANGUAGE_ALIASES.get(language.strip().lower(), "en")


def generate_response(category: str | None, language: str = "en") -> str:
    code = language_code(language)
    if category in RESPONSES:
        return RESPONSES[category][code]
    return FALLBACK_RESPONSE[code]
