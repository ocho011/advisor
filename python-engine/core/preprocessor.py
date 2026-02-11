import re
from typing import List, Tuple
from difflib import SequenceMatcher


class TextPreprocessor:
    def __init__(self):
        self.korean_pattern = re.compile(r"[가-힣]+")
        self.english_pattern = re.compile(r"[a-zA-Z]+")
        self.number_pattern = re.compile(r"\d+")

    def preprocess(self, text: str) -> str:
        text = self._normalize_whitespace(text)
        text = self._remove_special_chars(text)
        return text.strip()

    def _normalize_whitespace(self, text: str) -> str:
        return " ".join(text.split())

    def _remove_special_chars(self, text: str) -> str:
        allowed = r"가-힣a-zA-Z0-9\s\.\,\!\?\;\:\'\"\(\)\[\]"
        return re.sub(f"[^{allowed}]", " ", text)

    def tokenize(self, text: str) -> List[str]:
        text = self.preprocess(text)
        tokens = []

        korean_tokens = self.korean_pattern.findall(text)
        tokens.extend(korean_tokens)

        english_tokens = self.english_pattern.findall(text)
        tokens.extend(t.lower() for t in english_tokens)

        number_tokens = self.number_pattern.findall(text)
        tokens.extend(number_tokens)

        return tokens

    def extract_sentences(self, text: str) -> List[str]:
        text = self.preprocess(text)
        sentences = re.split(r"(?<=[.!?])\s+", text)
        return [s.strip() for s in sentences if s.strip()]

    def get_ngrams(self, tokens: List[str], n: int = 2) -> List[Tuple[str, ...]]:
        if len(tokens) < n:
            return []
        return [tuple(tokens[i : i + n]) for i in range(len(tokens) - n + 1)]
