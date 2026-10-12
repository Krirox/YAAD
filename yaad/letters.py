"""Spell Prisma's Devanagari back into the Latin of the practice index.

Hinglish is sent to Prisma as hi-IN. The transcript comes back in Devanagari,
including English words spelled by sound. The ranker matches Latin names.
"""

from __future__ import annotations

import re

# Longer phrases first. These are the spellings Prisma actually returned,
# including a few near-misses of the same town or number. A destroyed name
# such as जानपतरा is not here: that miss has to be beaten in the audio.
_PHRASES = (
    ("सवा एक लाख", "sawa ek lakh"),
    ("सवा 1,00,000", "sawa ek lakh"),
    ("सवा इखलाक", "sawa ek lakh"),
    ("मुरुगन पिल्लाई", "Murugan Pillai"),
    ("मुरुगन पिल्लाइ", "Murugan Pillai"),
    ("मुरुगन पिल्लई", "Murugan Pillai"),
    ("तुलाराम वर्मा", "Tularam Verma"),
    ("गणपत राओ", "Ganpat Rao"),
    ("हरप्रीत कौर", "Harpreet Kaur"),
    ("निर्मला जोशी", "Nirmala Joshi"),
    ("तुलरुम वर्मा", "Tularam Verma"),
    ("प्रकाश यादव", "Prakash Yadav"),
    ("पद्मा हेग्डे", "Padma Hegde"),
    ("पद्मा हेगदे", "Padma Hegde"),
    ("पद्मा हिगदे", "Padma Hegde"),
    ("कामला देवी", "Kamla Devi"),
    ("कमला देवी", "Kamla Devi"),
    ("गणपत राव", "Ganpat Rao"),
    ("हुसैन अली", "Hussain Ali"),
    ("ए क्लैक", "ek lakh"),
    ("डू लाख", "do lakh"),
    ("डू लक", "do lakh"),
    ("डेढ़ लाख", "dedh lakh"),
    ("राम सिंह", "Ram Singh"),
    ("रामसिंह", "Ram Singh"),
    ("सीताराम", "Sitaram"),
    ("खैरथौल", "Khairthal"),
    ("खरथौल", "Khairthal"),
    ("खैरथल", "Khairthal"),
    ("खारथल", "Khairthal"),
    ("अल्हौर", "Alwar"),
    ("सीतापुर", "Sitapur"),
    ("सीतपुर", "Sitapur"),
    ("लखनऊ", "Lucknow"),
    ("अमृतसर", "Amritsar"),
    ("बिलासपुर", "Bilaspur"),
    ("प्रयागराज", "Prayagraj"),
    ("प्रयाग", "Prayagraj"),
    ("मैसूरु", "Mysuru"),
    ("मैसूर", "Mysuru"),
    ("मदुरै", "Madurai"),
    ("नाशिक", "Nashik"),
    ("पटना", "Patna"),
    ("दशहरा", "Dussehra"),
    ("डिपॉजिट", "deposit"),
    ("म्यूचवल", "mutual"),
    ("एजेंट", "agent"),
    ("एखलाक", "ek lakh"),
    ("एकलाक", "ek lakh"),
    ("बैंक्स", "bank"),
    ("बैंक", "bank"),
    ("हज़ार", "hazaar"),
    ("हजार", "hazaar"),
    ("फंड", "fund"),
    ("लाख", "lakh"),
)

_CONS = {
    "क": "k", "ख": "kh", "ग": "g", "घ": "gh", "ङ": "ng",
    "च": "ch", "छ": "chh", "ज": "j", "झ": "jh", "ञ": "ny",
    "ट": "t", "ठ": "th", "ड": "d", "ढ": "dh", "ण": "n",
    "त": "t", "थ": "th", "द": "d", "ध": "dh", "न": "n",
    "प": "p", "फ": "ph", "ब": "b", "भ": "bh", "म": "m",
    "य": "y", "र": "r", "ल": "l", "व": "v",
    "श": "sh", "ष": "sh", "स": "s", "ह": "h",
}
_NUKTA = {"क": "q", "ख": "kh", "ग": "g", "ज": "z", "फ": "f", "ड": "r", "ढ": "rh"}
_VOWELS = {
    "अ": "a", "आ": "aa", "इ": "i", "ई": "ee", "उ": "u", "ऊ": "oo",
    "ऋ": "ri", "ए": "e", "ऐ": "ai", "ओ": "o", "औ": "au",
}
_MATRAS = {
    "ा": "aa", "ि": "i", "ी": "ee", "ु": "u", "ू": "oo", "ृ": "ri",
    "े": "e", "ै": "ai", "ो": "o", "ौ": "au",
}
_HALANT = "्"
_NUKTA_MARK = "़"
_DEV = re.compile(r"[\u0900-\u097F]")


def _transliterate(token: str) -> str:
    out = []
    chars = list(token)
    index = 0
    while index < len(chars):
        char = chars[index]
        if char in _VOWELS:
            out.append(_VOWELS[char])
            index += 1
            continue
        if char not in _CONS:
            if char.isascii():
                out.append(char)
            index += 1
            continue
        base = _CONS[char]
        index += 1
        if index < len(chars) and chars[index] == _NUKTA_MARK:
            base = _NUKTA.get(char, base)
            index += 1
        if index < len(chars) and chars[index] == _HALANT:
            out.append(base)
            index += 1
            continue
        if index < len(chars) and chars[index] in _MATRAS:
            out.append(base + _MATRAS[chars[index]])
            index += 1
        else:
            out.append(base + "a")
        if index < len(chars) and chars[index] in ("ं", "ँ"):
            out.append("n")
            index += 1
    spelled = "".join(out)
    if spelled.endswith("a") and not spelled.endswith("aa"):
        spelled = spelled[:-1]
    return spelled


def to_latin(text: str) -> str:
    """Return Latin for a Prisma transcript. Latin in is Latin out."""
    if not text:
        return ""
    folded = text.replace("।", " ")
    for src, dst in _PHRASES:
        folded = folded.replace(src, dst)
    pieces = []
    for raw in re.split(r"(\s+)", folded):
        if not raw or raw.isspace() or not _DEV.search(raw):
            pieces.append(raw)
            continue
        match = re.match(r"^(.*?)([,.;:!?]+)$", raw)
        core, punct = (match.group(1), match.group(2)) if match else (raw, "")
        pieces.append(_transliterate(core) + punct)
    return "".join(pieces)
