"""Converts the HTML description of a station to German text as it should be spoken."""

import html
import re

from num2words import num2words

MONTHS = ["Januar", "Februar", "März", "April", "Mai", "Juni", "Juli", "August",
          "September", "Oktober", "November", "Dezember"]
YEAR = r"(?:1\d|20)\d\d"

# Add words here which the voice pronounces wrongly, e.g. local names
REPLACEMENTS = {
    "z. B.": "zum Beispiel", "z.B.": "zum Beispiel", "u. a.": "unter anderem", "d. h.": "das heißt",
    "ca.": "circa", "z.": "zum", "Aug.": "August", "Wilh.": "Wilhelm", "St.": "Sankt", "Dr.": "Doktor",
    "bzw.": "beziehungsweise", "u.": "und", "Hr.": "Herrn", "R.K.": "R K", "T·B": "T B", "Pkw": "PKW",
    "m²": "Quadratmeter", "cm": "Zentimeter",
    "Ludwig IV.": "Ludwig den Vierten", "Hochbehälter I": "Hochbehälter eins",
    "Wasserhochbehälter I": "Wasserhochbehälter eins", "Reservoir III": "Reservoir drei",
}


def cardinal(number: str) -> str:
    return num2words(int(number), lang="de")


def year(number: str) -> str:
    return num2words(int(number), lang="de", to="year") if 1100 <= int(number) < 2000 else cardinal(number)


def ordinals(match: re.Match) -> str:
    """'im 15. und 16. ' -> 'im fünfzehnten und sechzehnten '"""
    article = match["article"] or ""
    ending = "" if article.strip().lower() in ("der", "die", "das", "ins") else "n"
    words = re.sub(r"(\d{1,2})\.", lambda m: num2words(int(m[1]), lang="de", to="ordinal") + ending, match["days"])
    return article + words


def normalize(text: str) -> str:
    text = re.sub(r"\s+", " ", text)
    text = text.replace("[??]", "").replace("[...]", "...").replace("[…]", "...").replace("…", "...")
    for source, spoken in REPLACEMENTS.items():
        text = re.sub(r"(?<!\w)" + re.escape(source) + r"(?!\w)", spoken, text)
    text = re.sub(r"[\[\]»«„“”\"]", "", text).replace("†", "gestorben ").replace("·", ",")
    text = re.sub(r"\b[MDCLXVI]{5,}\b", lambda m: " ".join(m[0]), text)

    # Dates and times: 17.07.1893 / 14./15.08.1982 / 3.15 Uhr
    text = re.sub(rf"\b(\d{{1,2}})\./(?=\d{{1,2}}\.\d\d\.{YEAR})", r"\1. und ", text)
    text = re.sub(rf"\b(\d{{1,2}})\.(0[1-9]|1[0-2])\.({YEAR})\b",
                  lambda m: f"{m[1]}. {MONTHS[int(m[2]) - 1]} {m[3]}", text)
    text = re.sub(r"\b(\d{1,2})\.([0-5]\d)(?: Uhr\b|(?=\s))",
                  lambda m: f"{cardinal(m[1])} Uhr" + (f" {cardinal(m[2])}" if int(m[2]) else ""), text)
    text = re.sub(r"(?P<article>\b(?:der|die|das|ins)\s)?(?P<days>\b\d{1,2}\.(?:(?:,| und| oder| auf den)\s\d{1,2}\.)*)"
                  rf"(?=\s(?:Jahrhundert|Klasse|Stock|{'|'.join(MONTHS)}))", ordinals, text, flags=re.I)

    # Years: 1799–1859 / 1758/59 / 1950er
    text = re.sub(rf"\b({YEAR})\s?[–-]\s?({YEAR})\b", lambda m: f"{year(m[1])} bis {year(m[2])}", text)
    text = re.sub(rf"\b({YEAR})/(\d\d)\b", lambda m: f"{year(m[1])} {cardinal(m[2])}", text)
    text = re.sub(rf"\b({YEAR})er\b", lambda m: year(m[1]) + "er", text)

    # Other numbers: 2–4 / 1.050 / 9,30
    text = re.sub(r"\b(\d+)\s?[–-]\s?(\d+)\b", lambda m: f"{cardinal(m[1])} bis {cardinal(m[2])}", text)
    text = re.sub(r"\b\d{1,3}(?:\.\d{3})+\b", lambda m: cardinal(m[0].replace(".", "")), text)
    text = re.sub(r"\b(\d+),(\d+)\b", lambda m: num2words(float(f"{m[1]}.{m[2]}"), lang="de"), text)
    text = re.sub(rf"\b{YEAR}\b", lambda m: year(m[0]), text)
    text = re.sub(r"\d+", lambda m: cardinal(m[0]), text)

    # Slashes, brackets and dashes become short pauses
    text = text.replace("/", ", ")
    text = re.sub(r"\s*[()]\s*", ", ", text)
    text = re.sub(r"\s[–-]\s", ", ", text)
    text = re.sub(r"\s+([,.;:!?])", r"\1", re.sub(r"\s+", " ", text))
    return re.sub(r",\s*([,.;:!?])", r"\1", text).strip(" ,")


def paragraphs(description: str | None) -> list[str]:
    text = re.sub(r"\s+", " ", description or "")
    text = re.sub(r"</?(?:p|div|br|li|h\d|ul|ol|tr|blockquote)\b[^>]*>", "\n", text)
    text = html.unescape(re.sub(r"<[^>]+>", "", text))
    return [spoken for spoken in map(normalize, text.split("\n")) if re.search(r"\w", spoken)]
