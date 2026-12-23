
import re
import unicodedata

LEGAL_SUFFIXES = {
    "ltd",
    "limited",
    "llc",
    "inc",
    "incorporated",
    "corp",
    "corporation",
    "company",
    "co",
}


def normalize_name(value):
    if value is None:
        return ""

    value = unicodedata.normalize("NFKC", str(value))
    value = value.casefold()
    value = value.replace("&", " and ")
    value = re.sub(r"['’`]", "", value)
    value = re.sub(r"[^a-z0-9\s]", " ", value)

    tokens = value.split()

    while tokens and tokens[-1] in LEGAL_SUFFIXES:
        tokens.pop()

    return " ".join(tokens)


def normalize_address(value):
    if value is None:
        return ""

    value = unicodedata.normalize("NFKC", str(value))
    value = value.casefold()

    replacements = {
        "street": "st",
        "road": "rd",
        "avenue": "ave",
        "boulevard": "blvd",
        "apartment": "apt",
    }

    value = re.sub(r"[^a-z0-9\s]", " ", value)
    tokens = value.split()
    tokens = [replacements.get(token, token) for token in tokens]

    return " ".join(tokens)


def normalize_phone(value):
    if value is None:
        return ""

    return re.sub(r"\D", "", str(value))
