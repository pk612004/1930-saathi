"""Scam-type classifier for the officer console.

Reads what the caller said (all caller turns of the transcript) and picks one of
seven scam types, with a confidence and a one-line reason an officer can check.

It is separate from ``extract.classify_fraud``: that one drives the dialog
(threat check, portal sub-category) and is left unchanged. This one gives the
officer a coarser, triage-oriented type and says how sure it is.

How it scores
-------------
Every type has cue phrases with a weight: 3 = strong (almost only said in this
scam), 2 = medium, 1 = weak (common in several scams). A type's score is the sum
of the weights of the distinct cues found.

    strength   = min(1, top_score / 5)          # enough evidence?
    margin     = top_score / (top_score + second_score)   # one clear winner?
    confidence = min(0.95, strength * margin)

A case is marked ``needs_review`` when confidence < REVIEW_THRESHOLD or the type
is ``other``. Rules, not a model: every decision is explained by the cues listed
in the reason. Negation ("OTP nahi diya") is NOT understood; see
docs/AI_OPENBUILD_CHANGES.md for the known failure cases.
"""
from __future__ import annotations

from dataclasses import asdict, dataclass, field
from typing import Dict, Iterable, List, Optional

from .extract import _has_any, _join_spelled, _norm

REVIEW_THRESHOLD = 0.6

SCAM_TYPES: Dict[str, dict] = {
    "kyc_bank": {
        "label": "KYC / bank impersonation",
        "cues": {
            3: ["kyc", "केवाईसी", "ਕੇਵਾਈਸੀ", "கேஒய்சி", "bank se call", "bank wala", "bank wale", "bank manager",
                "bank officer", "from sbi", "head office", "pan update", "pan card is not linked", "pan link",
                "account band ho", "account block", "account will be blocked", "card block", "बैंक से कॉल",
                "बैंक से फोन", "खाता बंद"],
            2: ["otp bata", "otp diya", "otp de diya", "otp share", "otp manga", "otp maanga", "otp le liya",
                "asked for the otp", "reward points", "credit card limit", "card number", "ओटीपी पूछा",
                "ओटीपी बताया", "ओटीपी दिया", "पेंडिंग है", "aadhaar update", "yono"],
            1: ["otp", "ओटीपी", "ਓਟੀਪੀ", "ஓடிபி", "link bheja", "लिंक भेजा", "anydesk", "any desk", "apk"],
        },
    },
    "digital_arrest": {
        "label": "Digital arrest",
        "cues": {
            3: ["digital arrest", "डिजिटल अरेस्ट", "ਡਿਜੀਟਲ ਅਰੈਸਟ", "டிஜிட்டல் அரெஸ்ட்", "cbi", "सीबीआई",
                "ਸੀਬੀਆਈ", "சிபிஐ", "enforcement directorate", "ed officer", "money laundering",
                "मनी लॉन्ड्रिंग", "arrest warrant", "narcotics", "under arrest"],
            2: ["parcel", "पार्सल", "ਪਾਰਸਲ", "பார்சல்", "drugs", "ड्रग्स", "customs", "fedex", "फेडेक्स",
                "mumbai police", "police", "पुलिस", "ਪੁਲਿਸ", "போலீஸ்", "uniform", "गिरफ्तार", "गिरफ़्तार",
                "arrest", "trai", "aapke naam pe case", "mere naam pe case", "court", "skype"],
            1: ["video call", "वीडियो कॉल", "case"],
        },
    },
    "investment_trading": {
        "label": "Investment / trading",
        "cues": {
            3: ["investment", "invested", "invest", "trading", "stock market", "share market", "crypto",
                "ipo", "निवेश", "ट्रेडिंग", "शेयर", "आईपीओ", "paise double", "double ho jayenge",
                "double kar denge"],
            2: ["profit", "returns", "high return", "stock tips", "tips dete", "withdraw", "withdrawal",
                "allotment", "अलॉटमेंट", "मुनाफा", "laga diye"],
            1: ["whatsapp group", "telegram group", "app pe", "tax"],
        },
    },
    "job_task": {
        "label": "Job / task scam",
        "cues": {
            3: ["job", "naukri", "नौकरी", "registration fee", "work from home", "part time", "offer letter",
                "joining", "घर बैठे काम", "task", "टास्क", "videos like", "video like", "like karne",
                "rating dene", "रेटिंग देने", "review dene"],
            2: ["salary", "commission", "prepaid", "security deposit", "interview", "kaam mila",
                "पहले पैसे जमा", "पैसे जमा करो"],
            1: ["telegram", "whatsapp", "fee"],
        },
    },
    "sextortion": {
        "label": "Sextortion",
        "cues": {
            3: ["sextortion", "nude", "obscene", "अश्लील", "blackmail", "ब्लैकमेल", "viral kar denge",
                "viral kar dega", "viral karne", "morphed", "morph", "private photos", "private video",
                "leak kar dega", "leak kar denge"],
            2: ["ladki ne video call", "video record", "record karke", "record kar li", "dating app",
                "family ko bhej", "send to my family", "रिश्तेदारों को भेजने", "badnaam", "warna"],
            1: ["video call", "वीडियो कॉल", "instagram", "facebook", "dhamki", "धमकी"],
        },
    },
    "upi_qr": {
        "label": "UPI / QR scam",
        "cues": {
            3: ["qr code", "qr scan", "qr", "क्यूआर", "collect request", "scan karwaya", "scan kiya",
                "pin daal", "pin dala", "upi pin", "पिन डाला"],
            2: ["paise receive", "receive karne", "olx", "army officer", "request aayi", "request bheji",
                "approve kar", "galti se paise", "galti se bhej", "wrong transfer", "cashback",
                "refund ke liye pin"],
            1: ["request"],
        },
    },
}

OTHER_LABEL = "Other / unclear"
ORDER = list(SCAM_TYPES)          # tie-break: earlier wins


def label_of(scam_type: Optional[str]) -> str:
    if scam_type in SCAM_TYPES:
        return SCAM_TYPES[scam_type]["label"]
    return OTHER_LABEL


@dataclass
class ScamClassification:
    scam_type: str
    label: str
    confidence: float
    reason: str
    needs_review: bool
    cues: List[str] = field(default_factory=list)
    scores: Dict[str, int] = field(default_factory=dict)

    def to_dict(self) -> Dict:
        return asdict(self)


def _score(text: str):
    t = _norm(text)
    t = t + " " + _join_spelled(t)
    scores: Dict[str, int] = {}
    hits: Dict[str, List[str]] = {}
    for key, info in SCAM_TYPES.items():
        found: List[tuple] = []
        for weight, phrases in info["cues"].items():
            for ph in _has_any(t, phrases):
                found.append((weight, ph))
        # a shorter cue inside a longer one already counted ("qr" in "qr code") adds nothing
        kept: List[tuple] = []
        for w, ph in sorted(found, key=lambda x: (-len(x[1]), -x[0])):
            if any(f" {ph} " in f" {k} " for _, k in kept):
                continue
            kept.append((w, ph))
        if kept:
            scores[key] = sum(w for w, _ in kept)
            hits[key] = [ph for w, ph in sorted(kept, key=lambda x: -x[0])]
    return scores, hits


def classify_text(text: str) -> ScamClassification:
    scores, hits = _score(text or "")
    if not scores:
        return ScamClassification("other", OTHER_LABEL, 0.0,
                                   "No scam-pattern words in the caller's account; officer to categorise.",
                                   True, [], {})
    ranked = sorted(scores.items(), key=lambda kv: (-kv[1], ORDER.index(kv[0])))
    top, s1 = ranked[0]
    s2 = ranked[1][1] if len(ranked) > 1 else 0
    strength = min(1.0, s1 / 5)
    margin = s1 / (s1 + s2)
    conf = round(min(0.95, strength * margin), 2)
    cues = hits[top]
    reason = f"Caller said " + ", ".join(f"'{c}'" for c in cues[:3])
    if s2:
        runner = ranked[1][0]
        reason += f"; also some {SCAM_TYPES[runner]['label']} cues ('{hits[runner][0]}')"
    elif s1 < 5:
        reason += "; few cues"
    reason += "."
    return ScamClassification(top, SCAM_TYPES[top]["label"], conf, reason,
                              conf < REVIEW_THRESHOLD, cues, dict(scores))


def caller_text(turns: Iterable) -> str:
    """Join what the caller said. Accepts Turn objects or dicts."""
    out = []
    for t in turns:
        role = t.get("role") if isinstance(t, dict) else getattr(t, "role", None)
        text = t.get("text") if isinstance(t, dict) else getattr(t, "text", "")
        if role == "caller" and text:
            out.append(text)
    return " . ".join(out)


def classify_case(case) -> ScamClassification:
    """Classify a Case from its caller turns (falls back to the opening narrative) and store the result."""
    text = caller_text(case.transcript) or case.narrative
    res = classify_text(text)
    case.scam_type = res.scam_type
    case.scam_label = res.label
    case.scam_confidence = res.confidence
    case.scam_reason = res.reason
    case.scam_needs_review = res.needs_review
    return res
