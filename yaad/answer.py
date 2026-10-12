"""The sentence Timbre is asked to speak. It never asks for money."""

from __future__ import annotations

from yaad.amounts import format_inr
from yaad.records import RECORDS

_KIND = {
    "life_insurance": {
        "hi-en": "a life-insurance amount",
        "hi-IN": "एक जीवन बीमा",
        "ta-IN": "ஒரு ஆயுள் காப்பீடு",
    },
    "bank_deposit": {
        "hi-en": "a bank deposit",
        "hi-IN": "एक बैंक जमा",
        "ta-IN": "ஒரு வங்கி வைப்பு",
    },
    "mutual_fund": {
        "hi-en": "a mutual fund",
        "hi-IN": "एक म्यूचुअल फंड",
        "ta-IN": "ஒரு மியூச்சுவல் ஃபண்ட்",
    },
}

_PAYER = {
    "life_insurance": {"hi-en": "insurer", "hi-IN": "बीमा कंपनी", "ta-IN": "காப்பீட்டு நிறுவனம்"},
    "bank_deposit": {"hi-en": "bank", "hi-IN": "बैंक", "ta-IN": "வங்கி"},
    "mutual_fund": {"hi-en": "fund company", "hi-IN": "फंड कंपनी", "ta-IN": "ஃபண்ட் நிறுவனம்"},
}

_PAPERS = {
    "life_insurance": {
        "hi-en": "his death certificate, your identity, and proof of a bank account",
        "hi-IN": "मृत्यु प्रमाण पत्र, आपकी पहचान, और बैंक खाते का प्रमाण",
        "ta-IN": "இறப்புச் சான்றிதழ், உங்கள் அடையாளம், மற்றும் வங்கிக் கணக்கு சான்று",
    },
    "bank_deposit": {
        "hi-en": "his death certificate, your identity, and the bank's claim form",
        "hi-IN": "मृत्यु प्रमाण पत्र, आपकी पहचान, और बैंक का दावा फॉर्म",
        "ta-IN": "இறப்புச் சான்றிதழ், உங்கள் அடையாளம், மற்றும் வங்கியின் கோரிக்கை படிவம்",
    },
    "mutual_fund": {
        "hi-en": "your identity, proof of the relationship, and the folio papers",
        "hi-IN": "आपकी पहचान, रिश्ते का प्रमाण, और फोलियो के कागज",
        "ta-IN": "உங்கள் அடையாளம், உறவுச் சான்று, மற்றும் ஃபோலியோ ஆவணங்கள்",
    },
}

VOICES = {
    "hi-en": "Poorvi",
    "hi-IN": "Nalini",
    "ta-IN": "Trisha",
}


def _record(record_id: str) -> dict:
    for record in RECORDS:
        if record["id"] == record_id:
            return record
    raise KeyError(record_id)


def speakable(result: dict, language: str = "hi-en") -> str:
    language = language if language in VOICES else "hi-en"
    if result["status"] == "refuse":
        return {
            "hi-en": "I cannot find a record that fits this memory. I will not guess. For a bank, the official door is UDGAM. For insurance, it is Bima Bharosa. For a mutual fund, it is MITRA. The public helpline is 1 5 5 2 5 5. I will not ask you for money, an OTP, or a transfer.",
            "hi-IN": "इस याद से कोई रिकॉर्ड नहीं मिलता। मैं अनुमान नहीं लगाऊँगी। बैंक के लिए आधिकारिक दरवाजा UDGAM है। बीमा के लिए बीमा भरोसा है। म्यूचुअल फंड के लिए MITRA है। सार्वजनिक हेल्पलाइन 1 5 5 2 5 5 है। मैं पैसे, OTP, या ट्रांसफर नहीं माँगूँगी।",
            "ta-IN": "இந்த நினைவுக்கு பொருந்தும் பதிவு இல்லை. நான் யூகிக்க மாட்டேன். வங்கிக்கு UDGAM. காப்பீட்டுக்கு Bima Bharosa. மியூச்சுவல் ஃபண்டுக்கு MITRA. பொது உதவி எண் 1 5 5 2 5 5. நான் பணம், OTP, அல்லது பரிமாற்றம் கேட்க மாட்டேன்.",
        }[language]
    if result["status"] == "question":
        question = result["question"]
        return {
            "hi-en": question + " I will not pick one until you answer. I will not ask you for money.",
            "hi-IN": "दो रिकॉर्ड पास-पास हैं। क्या घर पर एजेंट आता था, या यह बैंक में या म्यूचुअल फंड में था? जब तक आप बताएँगी, मैं एक को नहीं चुनूँगी। मैं पैसे नहीं माँगूँगी।",
            "ta-IN": "இரண்டு பதிவுகள் நெருக்கமாக உள்ளன. வீட்டுக்கு ஒரு முகவர் வந்தாரா, அல்லது இது வங்கியிலா, மியூச்சுவல் ஃபண்டிலா? நீங்கள் சொல்லும் வரை நான் ஒன்றைத் தேர்ந்தெடுக்க மாட்டேன். நான் பணம் கேட்க மாட்டேன்.",
        }[language]
    record = _record(result["winner_id"])
    amount = format_inr(record["amount_inr"])
    kind = _KIND[record["kind"]][language]
    payer = _PAYER[record["kind"]][language]
    papers = _PAPERS[record["kind"]][language]
    if language == "hi-IN":
        return (
            f"एक रिकॉर्ड मिलता है। {record['person']}, {record['place']} के पास, {kind}, {amount} रुपये। "
            "यह एक प्रैक्टिस सूची पर खोज है। यह भुगतान नहीं है। "
            f"{payer} ये तीन कागज माँगेगी: {papers}। मैं इन्हें एक बार, धीरे से बोलती हूँ। "
            "सार्वजनिक हेल्पलाइन 1 5 5 2 5 5 है। मैं पैसे, OTP, या ट्रांसफर नहीं माँगूँगी।"
        )
    if language == "ta-IN":
        return (
            f"ஒரு பதிவு பொருந்துகிறது. {record['person']}, {record['place']} அருகில், {kind}, {amount} ரூபாய். "
            "இது ஒரு பயிற்சி பட்டியலில் தேடல். இது பணம் கொடுப்பது அல்ல. "
            f"{payer} மூன்று ஆவணங்கள் கேட்கும்: {papers}. நான் இதை ஒரு முறை, மெதுவாகச் சொல்கிறேன். "
            "பொது உதவி எண் 1 5 5 2 5 5. நான் பணம், OTP, அல்லது பரிமாற்றம் கேட்க மாட்டேன்."
        )
    return (
        f"One record fits. {record['person']}, near {record['place']}, {kind} of Rs {amount}. "
        "This is a search on a practice list, so it is not a payment. "
        f"The {payer} will ask for {papers}. I will say those once, slowly. "
        "The public helpline is 1 5 5 2 5 5. I will not ask you for money, an OTP, or a transfer."
    )
