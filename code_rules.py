"""Rule-based coding of opinion/response pairs (Japanese text).

Two variables are coded from the text of each pair:

* ``is_request``     -- whether the opinion takes the form of a request
                        (as opposed to a question or a comment).
* ``response_type``  -- how the developer answered:
                        accepted / deferred / declined / counter_request /
                        answer_only / none

A third helper, ``guess_use_type``, classifies the project outline into one of
the use types used by the web tool.

The rules are dictionaries of regular expressions. They are deliberately simple
and fully listed here so that another community can read, test and change them.
The order of the response rules matters: the first matching type wins, except
that an explicit "deferred" note in the report's remarks section overrides the
text rule (see ``parse_form2.py``).

Everything here applies to Japanese. An English rule set is a planned extension
(``code_rules_en.py``) and should keep the same function names.
"""

from __future__ import annotations

import re

# ---------------------------------------------------------------------------
# 1. Request form (opinion side)
# ---------------------------------------------------------------------------
REQUEST_PATTERNS = [
    r"[てで](?:欲し|ほし)い", r"(?:頂|いただ)きたい", r"(?:頂|いただ)け(?:ない|ません)か", r"(?:下|くだ)さい", r"お願い",
    r"べき", r"求め", r"必要(?:が|だ|です|と)", r"配慮(?:を|して)", r"検討(?:を|して|頂|いただ)",
    r"(?:避け|やめ)て", r"要望", r"希望", r"でき(?:ない|ません)か", r"(?:ない|ません)か[。？?]?\s*$",
]
_REQUEST_RE = re.compile("|".join(REQUEST_PATTERNS))


def is_request(opinion: str) -> bool:
    """True if the opinion is phrased as a request."""
    return bool(_REQUEST_RE.search(opinion or ""))


# ---------------------------------------------------------------------------
# 2. Response type (developer side). First match wins, top to bottom.
# ---------------------------------------------------------------------------
RESPONSE_RULES = [
    ("counter_request", [r"(?:教えて|お聞かせ|ご相談させて)(?:頂|いただ|下さ|くださ)", r"ご意見を(?:頂|いただ)き", r"ご要望を(?:お聞かせ|教えて)"]),
    ("deferred", [r"検討(?:し|させて|いたし|させていただ)", r"持ち帰", r"相談(?:の上|して|させて)", r"改めて", r"後日", r"確認(?:し|させて)(?:て|いた)?(?:ご|御)?回答", r"回答(?:は|を)?(?:後日|改めて|追って)", r"検討中"]),
    ("declined", [r"でき(?:ません|かね|ない)", r"困難", r"難しい", r"予定(?:は|が)(?:ありません|ない|ございません)", r"変更(?:は)?(?:ありません|ない|なし|いたしません|しません)", r"対応(?:は)?(?:できません|しかねます|いたしかねます)", r"ご理解(?:を)?(?:頂|いただ|下さ|くださ|お願い|賜)", r"(?:計画|予定|原案)(?:の)?(?:どおり|通り)", r"(?:現行|当初)(?:の)?計画(?:の)?まま"]),
    # A commitment to do something: the response ends in a polite verb form
    # (…します／…とします／…設けます／…しません) or states an agreement.
    ("accepted", [r"(?:ます|ません)[。」]?\s*$", r"(?:そのように|ご要望(?:の)?とおり|ご意見(?:の)?とおり)", r"(?:する|させていただく)(?:予定|方向|こととし)", r"承知(?:し|いたし)ました", r"了解(?:し|いたし)ました", r"加入します", r"締結します"]),
    # Anything else (typically a factual answer ending in です) is answer_only.
]
_RESPONSE_RES = [(t, re.compile("|".join(p))) for t, p in RESPONSE_RULES]


def response_type(response: str) -> str:
    """Classify the developer's response. Empty text -> 'none'."""
    text = (response or "").strip()
    if not text:
        return "none"
    for rtype, rx in _RESPONSE_RES:
        if rx.search(text):
            return rtype
    return "answer_only"


# ---------------------------------------------------------------------------
# 3. Use type of the project (from the outline text)
# ---------------------------------------------------------------------------
USE_TYPE_KEYWORDS = [
    ("簡易宿所", ["簡易宿所", "ゲストハウス", "ホステル", "町家宿", "一棟貸"]),
    ("ホテル・旅館", ["ホテル", "旅館"]),
    ("民泊（住宅宿泊事業）", ["民泊", "住宅宿泊事業"]),
    ("共同住宅・マンション", ["共同住宅", "マンション", "集合住宅", "アパート", "賃貸住宅"]),
    ("福祉施設", ["老人ホーム", "福祉", "介護", "デイサービス", "保育"]),
    ("事務所・店舗", ["事務所", "店舗", "オフィス", "飲食店", "物販"]),
    ("駐車場・その他", ["駐車場", "倉庫", "工場"]),
    ("戸建住宅", ["戸建", "専用住宅", "個人住宅", "住宅"]),
]

# Internal (English) identifiers used in the public data files.
USE_TYPE_IDS = {
    "簡易宿所": "guesthouse",
    "ホテル・旅館": "hotel_ryokan",
    "民泊（住宅宿泊事業）": "short_term_rental",
    "共同住宅・マンション": "apartment",
    "戸建住宅": "detached_house",
    "事務所・店舗": "office_retail",
    "福祉施設": "welfare_facility",
    "駐車場・その他": "parking_other",
}
LODGING_TYPES = {"簡易宿所", "ホテル・旅館", "民泊（住宅宿泊事業）"}


def guess_use_type(outline: str) -> str:
    """Return the Japanese use-type label for a project outline ('' if unknown)."""
    text = outline or ""
    for label, kws in USE_TYPE_KEYWORDS:
        if any(k in text for k in kws):
            return label
    return ""


UNMANNED_PATTERNS = [r"無人", r"常駐(?:し|せず|なし|はしない|はありません|いない)", r"フロント(?:なし|を置かない|は設けない)"]
_UNMANNED_RE = re.compile("|".join(UNMANNED_PATTERNS))


def mentions_unmanned(text: str) -> bool:
    """True if the text says the lodging will operate without on-site staff."""
    return bool(_UNMANNED_RE.search(text or ""))


if __name__ == "__main__":
    tests = [
        ("道路側に植栽をして欲しい。", "建物東側に植栽を計画します。"),
        ("軒裏は濃い色にして下さい。", "社内で検討させていただきます。"),
        ("塀をセットバックできませんか。", "構造上、それはできません。"),
        ("各階の定員は何人ですか。", "1階が5人、2階が3人です。"),
    ]
    for o, r in tests:
        print(is_request(o), response_type(r), "|", o, "->", r)
