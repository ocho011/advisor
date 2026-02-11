import math
from typing import List, Dict, Tuple
from collections import Counter
from difflib import SequenceMatcher


class SimilarityCalculator:
    def levenshtein_distance(self, s1: str, s2: str) -> int:
        if len(s1) < len(s2):
            return self.levenshtein_distance(s2, s1)

        if len(s2) == 0:
            return len(s1)

        previous_row = range(len(s2) + 1)
        for i, c1 in enumerate(s1):
            current_row = [i + 1]
            for j, c2 in enumerate(s2):
                insertions = previous_row[j + 1] + 1
                deletions = current_row[j] + 1
                substitutions = previous_row[j] + (c1 != c2)
                current_row.append(min(insertions, deletions, substitutions))
            previous_row = current_row

        return previous_row[-1]

    def levenshtein_similarity(self, s1: str, s2: str) -> float:
        if not s1 and not s2:
            return 100.0
        if not s1 or not s2:
            return 0.0

        distance = self.levenshtein_distance(s1, s2)
        max_len = max(len(s1), len(s2))
        return (1 - distance / max_len) * 100

    def cosine_similarity(self, tokens1: List[str], tokens2: List[str]) -> float:
        if not tokens1 or not tokens2:
            return 0.0

        counter1 = Counter(tokens1)
        counter2 = Counter(tokens2)

        all_tokens = set(counter1.keys()) | set(counter2.keys())

        dot_product = sum(counter1[t] * counter2[t] for t in all_tokens)
        magnitude1 = math.sqrt(sum(c**2 for c in counter1.values()))
        magnitude2 = math.sqrt(sum(c**2 for c in counter2.values()))

        if magnitude1 == 0 or magnitude2 == 0:
            return 0.0

        return (dot_product / (magnitude1 * magnitude2)) * 100

    def jaccard_similarity(self, tokens1: List[str], tokens2: List[str]) -> float:
        if not tokens1 or not tokens2:
            return 0.0

        set1 = set(tokens1)
        set2 = set(tokens2)

        intersection = len(set1 & set2)
        union = len(set1 | set2)

        if union == 0:
            return 0.0

        return (intersection / union) * 100

    def sequence_similarity(self, s1: str, s2: str) -> float:
        return SequenceMatcher(None, s1, s2).ratio() * 100

    def calculate_weighted_similarity(
        self, text1: str, text2: str, tokens1: List[str], tokens2: List[str]
    ) -> Dict[str, float]:
        levenshtein = self.levenshtein_similarity(text1, text2)
        cosine = self.cosine_similarity(tokens1, tokens2)
        jaccard = self.jaccard_similarity(tokens1, tokens2)
        sequence = self.sequence_similarity(text1, text2)

        weights = {
            "levenshtein": 0.20,
            "cosine": 0.25,
            "jaccard": 0.15,
            "sequence": 0.40,
        }

        overall = (
            levenshtein * weights["levenshtein"]
            + cosine * weights["cosine"]
            + jaccard * weights["jaccard"]
            + sequence * weights["sequence"]
        )

        return {
            "overall": overall,
            "levenshtein": levenshtein,
            "cosine": cosine,
            "jaccard": jaccard,
            "sequence": sequence,
        }
