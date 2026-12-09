"""MSA main-building wayfinding, taken from the official wall map next to the kiosk.

The wall map shows the main building as two halves joined by a round central hall:

* Faculties of Science and Technology side: wings C (light blue), D (red), E (green)
* Faculties of Arts and Humanities side:   wings A (orange), B (dark blue)
* Entrances I, II, III, IV.
* Door signs read  <wing><room number>, and the first digit is the floor: B201 = wing B, floor 2, room 201.

GPS points were read from Google Maps once (online) and stored here, so the kiosk
itself stays offline. The phone QR codes only open Google Maps on the student's phone.
"""

from __future__ import annotations

import os
import re
from typing import Any, Dict, Optional
from urllib.parse import quote

# Google Maps pins (read 2026-12-08).
GPS = {
    "campus": {"lat": 29.9567006, "lng": 30.9579462, "label": "MSA University main building", "plus_code": "XX45+M5"},
    "science": {"lat": 29.9567974, "lng": 30.9568709, "label": "Science & Technology side (MSA Engineering building pin)"},
    "dentistry": {"lat": 29.9563807, "lng": 30.9571494, "label": "Faculty of Dentistry pin"},
    "arts": {"lat": 29.9572326, "lng": 30.9585808, "label": "Arts & Humanities side (MSA Admission Office pin)"},
    # Google Maps place "Msa Student Services Building SSB" (Plus Code XX44+XW3). On satellite view
    # it is the building with the big semicircular stepped seating that faces the open-air Roman
    # theatre, the round plaza where the two halves of the main building meet (about 30 m away).
    "ssb": {"lat": 29.9573897, "lng": 30.9572984, "label": "SSB (Student Services Building, Building 2)", "plus_code": "XX44+XW3"},
}

# Student Affairs, the SSB and "Building 2" (its number on MSA's official building list).
SSB_RE = re.compile(
    r"\bssb\b|student\s+(?:services?\s+building|affairs)|\bbuilding\s+(?:2|two)\b|"
    r"شؤون\s*الطلاب|شئون\s*الطلاب|خدمات\s*الطلاب|مبن[ىي]\s*(?:2|٢|اتنين|اثنين)(?![0-9٠-٩])",
    re.IGNORECASE,
)
# Only answer with directions when the question is about finding it (not e.g. "call Student Affairs").
SSB_PLACE_RE = re.compile(
    r"\b(where|location|located|find|get to|go to|take me|guide|directions?|way|building|office|ssb)\b|"
    r"فين|اين|أين|مكان|موقع|اروح|أروح|وصلني|ارشدني|أرشدني|مبن[ىي]|مكتب",
    re.IGNORECASE,
)

SIDES = {
    "science": {
        "en": "Faculties of Science and Technology side",
        "ar": "جهة كليات العلوم والتكنولوجيا",
        "faculties_en": "Dentistry, Pharmacy, Engineering, Biotechnology and Computer Science",
        "faculties_ar": "طب الأسنان والصيدلة والهندسة والتكنولوجيا الحيوية وعلوم الحاسب",
        "wings": ["C", "D", "E"],
    },
    "arts": {
        "en": "Faculties of Arts and Humanities side",
        "ar": "جهة كليات الآداب والعلوم الإنسانية",
        "faculties_en": "Languages, Mass Communication and Management Sciences",
        "faculties_ar": "اللغات والإعلام والعلوم الإدارية",
        "wings": ["A", "B"],
    },
}

WINGS = {
    "A": {"side": "arts", "color": "#E8912D", "en_color": "orange", "ar_color": "البرتقالي", "entrance": "I"},
    "B": {"side": "arts", "color": "#2F5DA8", "en_color": "dark blue", "ar_color": "الأزرق الغامق", "entrance": "II"},
    "C": {"side": "science", "color": "#5BC0DE", "en_color": "light blue", "ar_color": "اللبني", "entrance": "III"},
    "D": {"side": "science", "color": "#D64541", "en_color": "red", "ar_color": "الأحمر", "entrance": "III"},
    "E": {"side": "science", "color": "#4CAF50", "en_color": "green", "ar_color": "الأخضر", "entrance": "IV"},
}

ENTRANCE_SIDE = {"I": "arts", "II": "arts", "III": "science", "IV": "science"}

# Where this kiosk stands. The wall-map photo shows "You are here" at entrance III.
KIOSK_ENTRANCE = os.environ.get("KIOSK_ENTRANCE", "III").strip().upper()
if KIOSK_ENTRANCE not in ENTRANCE_SIDE:
    KIOSK_ENTRANCE = "III"

ROOM_RE = re.compile(r"(?<![A-Za-z0-9])([A-Ea-e])\s*[-#]?\s*([0-9])([0-4])([0-9])(?![0-9])")
WING_RE = re.compile(r"(?:\b(?:building|wing|block)\s+|(?:مبنى|مبني|جناح)\s*)([A-Ea-e])\b", re.IGNORECASE)


# ------------------------------------------------ spoken Arabic room codes
# Whisper writes a spoken "قاعة سي مية وحداشر" as words, sometimes glued together
# ("سيمية وحداش"). These tables turn it back into the door code C111.
_AR_LETTERS = {"ايه": "A", "بي": "B", "سي": "C", "دي": "D", "اي": "E"}
_AR_NUMBERS = {
    "صفر": 0, "زيرو": 0, "واحد": 1, "اتنين": 2, "اثنين": 2, "تلاته": 3, "ثلاثه": 3, "اربعه": 4, "خمسه": 5,
    "سته": 6, "سبعه": 7, "تمانيه": 8, "ثمانيه": 8, "تسعه": 9, "عشره": 10,
    "حداشر": 11, "احداشر": 11, "حداش": 11, "احدعشر": 11, "اتناشر": 12, "اتناش": 12, "تلتاشر": 13, "تلتاش": 13,
    "اربعتاشر": 14, "اربعتاش": 14, "اربعطاشر": 14, "خمستاشر": 15, "خمستاش": 15, "ستاشر": 16, "ستاش": 16,
    "سبعتاشر": 17, "سبعتاش": 17, "تمنتاشر": 18, "تمنتاش": 18, "تسعتاشر": 19, "تسعتاش": 19,
    "عشرين": 20, "تلاتين": 30, "ثلاثين": 30, "اربعين": 40,
    "ميه": 100, "مايه": 100, "مائه": 100, "ميت": 100, "ميتين": 200, "مائتين": 200, "تلتميه": 300, "ربعميه": 400,
    "خمسميه": 500, "ستميه": 600, "سبعميه": 700, "تمنميه": 800, "تسعميه": 900,
}
_AR_NORM = str.maketrans({"أ": "ا", "إ": "ا", "آ": "ا", "ة": "ه", "ى": "ي"})


def _ar_number(word: str) -> Optional[int]:
    w = word.translate(_AR_NORM)
    if w in _AR_NUMBERS:
        return _AR_NUMBERS[w]
    if w.startswith("و") and w[1:] in _AR_NUMBERS:  # "وحداشر", "وعشرين"
        return _AR_NUMBERS[w[1:]]
    return None


def _ar_letter(word: str) -> Optional[tuple]:
    """('C', rest) for 'سي' or a glued 'سيميه' (rest = 'ميه')."""
    w = word.translate(_AR_NORM)
    for name in sorted(_AR_LETTERS, key=len, reverse=True):
        if w == name:
            return _AR_LETTERS[name], ""
        if w.startswith(name) and _ar_number(w[len(name):]) is not None:
            return _AR_LETTERS[name], w[len(name):]
    return None


def spoken_room_codes(text: str) -> str:
    """'فين قاعة سي مية وحداشر؟' -> 'فين قاعة C111؟'. Text without a spoken code is returned unchanged."""
    if not text or not re.search(r"[؀-ۿ]", text):
        return text
    tokens = re.findall(r"[ء-ي]+|[A-Za-z]+|\d+|[^\sء-يA-Za-z\d]+|\s+", text)
    out, i = [], 0
    while i < len(tokens):
        hit = _ar_letter(tokens[i]) if re.match(r"[ء-ي]", tokens[i]) else None
        if hit is None:
            # Latin letter followed by Arabic number words: "C مية وحداشر"
            if re.fullmatch(r"[A-Ea-e]", tokens[i]):
                hit = (tokens[i].upper(), "")
            else:
                out.append(tokens[i]); i += 1
                continue
        letter, rest = hit
        values = [_ar_number(rest)] if rest else []
        j = i + 1
        while j < len(tokens):
            if tokens[j].isspace() or tokens[j] == "و":
                j += 1
                continue
            v = _ar_number(tokens[j])
            if v is None:
                break
            values.append(v)
            j += 1
        while j > i + 1 and tokens[j - 1].isspace():  # keep the space before the next word
            j -= 1
        code = None
        if len(values) == 3 and all(v < 10 for v in values):  # digit by digit: "سي واحد واحد واحد"
            code = "".join(str(v) for v in values)
        elif values:
            total = sum(values)
            if 0 <= total <= 999 and any(v >= 100 for v in values):
                code = f"{total:03d}"
        if code and re.fullmatch(r"[0-9][0-4][0-9]", code):
            out.append(letter + code)
            i = j
        else:
            out.append(tokens[i]); i += 1
    return "".join(out)


def _gmaps_url(point: str) -> str:
    p = GPS[point]
    return (
        "https://www.google.com/maps/dir/?api=1&travelmode=walking&destination="
        + quote(f"{p['lat']},{p['lng']}")
    )


def _point_for_wing(wing: str) -> str:
    return WINGS[wing]["side"]


def map_payload(
    highlight: list[str],
    route_to: Optional[str] = None,
    floor: Optional[str] = None,
    segment: Optional[str] = None,
    room: Optional[str] = None,
    point: str = "campus",
) -> Dict[str, Any]:
    """Data the kiosk needs to draw the offline map and the phone QR code."""
    return {
        "highlight": highlight,
        "route_to": route_to,
        "kiosk": KIOSK_ENTRANCE,
        "floor": floor,
        "segment": segment,
        "room": room,
        "gps": GPS[point],
        "gmaps_url": _gmaps_url(point),
        "qr": f"/static/img/qr/{point}.svg",
    }


def _route_text(wing: str, is_ar: bool) -> str:
    info = WINGS[wing]
    side = info["side"]
    same_side = ENTRANCE_SIDE[KIOSK_ENTRANCE] == side
    if is_ar:
        if same_side:
            return (
                f"إنت واقف عند مدخل {KIOSK_ENTRANCE} في {SIDES[side]['ar']}، "
                f"والجناح {wing} ({info['ar_color']}) في نفس الجهة. اتبع اللون {info['ar_color']} على الحيطان."
            )
        return (
            f"إنت واقف عند مدخل {KIOSK_ENTRANCE}. امشي في الممر الرئيسي لحد القاعة الدائرية في النص، "
            f"وعدّي على {SIDES[side]['ar']}، واتبع اللون {info['ar_color']} لحد جناح {wing}. "
            f"لو جاي من بره، أقرب مدخل هو مدخل {info['entrance']}."
        )
    if same_side:
        return (
            f"You are at Entrance {KIOSK_ENTRANCE} on the {SIDES[side]['en']}, the same side as Wing {wing}. "
            f"Follow the {info['en_color']} colour on the walls."
        )
    return (
        f"You are at Entrance {KIOSK_ENTRANCE}. Walk along the main corridor to the round central hall, "
        f"cross to the {SIDES[side]['en']} and follow the {info['en_color']} colour to Wing {wing}. "
        f"From outside, the nearest door is Entrance {info['entrance']}."
    )


def describe_room(question: str, is_ar: bool) -> Optional[Dict[str, Any]]:
    """Decode a main-building door sign such as E225 or 'C 104'."""
    m = ROOM_RE.search(question or "")
    if not m:
        return None
    wing = m.group(1).upper()
    floor = m.group(2)
    room = f"{m.group(2)}{m.group(3)}{m.group(4)}"  # B201 -> room 201 on floor 2
    code = f"{wing}{room}"
    info = WINGS[wing]
    side = SIDES[info["side"]]
    if is_ar:
        head = f"قاعة {code}: جناح {wing} ({info['ar_color']}) في {side['ar']}، الدور {floor}، غرفة {room}."
        steps = f"{_route_text(wing, True)} بعد كده اطلع أقرب سلم للدور {floor}، ودور على غرفة {room}."
    else:
        head = f"Room {code} is in Wing {wing} ({info['en_color']}) on the {side['en']}: floor {floor}, room {room}."
        steps = f"{_route_text(wing, False)} Then take the nearest stairs to floor {floor} and look for room {room}."
    return {
        "answer": f"{head}\n\n{steps}",
        "code": code,
        "campus_map": map_payload([wing], wing, floor, None, room, point=_point_for_wing(wing)),
    }


def describe_wing(question: str, is_ar: bool) -> Optional[Dict[str, Any]]:
    """Answer 'where is building/wing C?' for the five main-building wings."""
    m = WING_RE.search(question or "")
    if not m:
        return None
    wing = m.group(1).upper()
    info = WINGS[wing]
    side = SIDES[info["side"]]
    if is_ar:
        head = f"جناح {wing} ({info['ar_color']}) في {side['ar']} ({side['faculties_ar']})."
    else:
        head = f"Wing {wing} ({info['en_color']}) is on the {side['en']} ({side['faculties_en']})."
    return {
        "answer": f"{head}\n\n{_route_text(wing, is_ar)}",
        "code": f"Building {wing}",
        "campus_map": map_payload([wing], wing, point=_point_for_wing(wing)),
    }


def _ssb_from_entrance(entrance: str, is_ar: bool) -> str:
    """Walk from a main-building entrance to the SSB (in front of the Roman theatre at the central hall)."""
    side = ENTRANCE_SIDE[entrance]
    if is_ar:
        along = "على جهة العلوم والتكنولوجيا ناحية جناح C" if side == "science" else "على جهة الآداب والعلوم الإنسانية"
        return (
            f"من مدخل {entrance}: امشي في الممر الرئيسي {along} لحد القاعة الدائرية في النص، حيث تتقابل جهتي المبنى. "
            "اطلع على المسرح الروماني المفتوح، ومبنى SSB هو المبنى اللي قدامه على طول، وله مدرجات نص دائرية كبيرة باصة على المسرح. "
            "المسافة حوالي دقيقتين مشي."
        )
    along = "along the Science and Technology side towards wing C" if side == "science" else "along the Arts and Humanities side"
    return (
        f"From Entrance {entrance}: walk the main corridor {along} to the round central hall, where the two halves of the building meet. "
        "Step out to the open-air Roman theatre; the SSB is the building right in front of it, with large semicircular stepped seating facing the theatre. "
        "It is about a 2 minute walk."
    )


def describe_ssb(question: str, is_ar: bool, force: bool = False) -> Optional[Dict[str, Any]]:
    """'Where is Student Affairs / the SSB / Building 2?' with a route from this kiosk's entrance."""
    q = question or ""
    if not force and not (SSB_RE.search(q) and SSB_PLACE_RE.search(q)):
        return None
    p = GPS["ssb"]
    if is_ar:
        head = (
            "شؤون الطلاب والتسجيل والأنشطة الطلابية في مبنى خدمات الطلاب SSB (مبنى 2). "
            "الـ SSB مبنى مستقل وليس جناح B في المبنى الرئيسي."
        )
        tail = f"دبوس خرائط جوجل: {p['lat']}، {p['lng']} (Plus Code {p['plus_code']}). امسح الكود لفتح الاتجاهات على موبايلك."
    else:
        head = (
            "Student Affairs, registration and student activities are in the SSB (Student Services Building, Building 2). "
            "The SSB is a separate building, not wing B of the main building."
        )
        tail = f"Google Maps pin: {p['lat']}, {p['lng']} (Plus Code {p['plus_code']}). Scan the code for walking directions on your phone."
    return {
        "answer": f"{head}\n\n{_ssb_from_entrance(KIOSK_ENTRANCE, is_ar)}\n\n{tail}",
        "code": "SSB",
        "campus_map": map_payload([], "SSB", point="ssb"),
    }


CAMPUS_LOCATION_RE = re.compile(
    r"google\s*maps?|gps|coordinates|\b(?:address|location)\s+of\s+(?:msa|the\s+university|the\s+campus)|"
    r"where\s+is\s+(?:msa(?:\s+university)?|the\s+university|the\s+campus)\s*[?.!]*\s*$|"
    r"جوجل\s*ماب|خرائط\s*جوجل|لوكيشن|عنوان\s*(?:الجامعة|الجامعه)|"
    r"(?:فين|موقع|مكان)\s*(?:الجامعة|الجامعه)\s*[؟?.!]*\s*$",
    re.IGNORECASE,
)


def describe_campus_location(question: str, is_ar: bool) -> Optional[Dict[str, Any]]:
    """'Where is MSA on Google Maps?' answered instantly, with the phone QR."""
    if not CAMPUS_LOCATION_RE.search(question or ""):
        return None
    c = GPS["campus"]
    if is_ar:
        answer = (
            "جامعة MSA عند تقاطع محور 26 يوليو مع طريق الواحات، 6 أكتوبر، الجيزة. "
            f"دبوس المبنى الرئيسي على خرائط جوجل: {c['lat']}، {c['lng']} (Plus Code {c['plus_code']}). "
            "امسح الكود عشان تفتح الاتجاهات على موبايلك."
        )
    else:
        answer = (
            "MSA University is at the 26 July Mehwar Road intersection with Wahat Road, 6th of October, Giza. "
            f"The Google Maps pin of the main building is {c['lat']}, {c['lng']} (Plus Code {c['plus_code']}). "
            "Scan the code to open walking directions on your phone."
        )
    return {"answer": answer, "code": "MSA campus", "campus_map": map_payload([], point="campus")}


def side_for_faculty_answer(answer: str) -> Optional[Dict[str, Any]]:
    """Highlight the right half of the building when an answer names a main-building faculty."""
    text = (answer or "").lower()
    science = re.search(r"dentist|pharmac|engineering|biotech|computer science|أسنان|اسنان|صيدل|هندس|حيوية|حاسب", text)
    arts = re.search(r"languages|mass communication|management|لغات|إعلام|اعلام|إدارية|ادارية", text)
    if science and not arts:
        return map_payload(SIDES["science"]["wings"], point="science")
    if arts and not science:
        return map_payload(SIDES["arts"]["wings"], point="arts")
    return None
