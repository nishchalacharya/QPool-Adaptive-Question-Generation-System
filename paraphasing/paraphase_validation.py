# paraphrase_validation.py
import re
import spacy
from typing import List

nlp = spacy.load("en_core_web_sm")
PLACEHOLDER_PATTERN = re.compile(r"\{\{.+?\}\}")

def is_placeholder_present(text: str) -> bool:
    return bool(PLACEHOLDER_PATTERN.search(text))

def validate_fib_text(fib_text: str, original_text: str) -> bool:
    if "______" not in fib_text:
        return False
    if is_placeholder_present(fib_text):
        return False

    candidate = fib_text.replace("______", "FOCUS")
    doc = nlp(candidate)

    for token in doc:
        if token.text == "FOCUS":
            if token.pos_ in ("NOUN", "PROPN", "ADJ", "NUM"):
                return True
    for nc in doc.noun_chunks:
        if "FOCUS" in nc.text:
            return True
    return False


def create_math_fib_fallback(question_text: str) -> str:
    text = question_text
    targets = [
        "number of parameters", "number of weights", "total number of parameters",
        "total number of weights", "number of neurons", "output dimension",
        "output size", "output dimension"
    ]
    lowered = text.lower()
    for t in targets:
        if t in lowered:
            idx = lowered.find(t)
            orig_sub = text[idx: idx + len(t)]
            return text.replace(orig_sub, "______", 1)

    doc = nlp(text)
    noun_chunks = list(doc.noun_chunks)
    if noun_chunks:
        noun_chunks.sort(key=lambda nc: len(nc.text.split()), reverse=True)
        return text.replace(noun_chunks[0].text, "______", 1)

    if "number" in lowered:
        return re.sub(r'\bnumber\b', '______', text, count=1, flags=re.IGNORECASE)

    return text.replace("?", " ______ ?")
