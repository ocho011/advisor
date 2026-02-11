from typing import List, Tuple, Dict
from dataclasses import dataclass


@dataclass
class SimilarityMatch:
    id: str
    match_type: str
    original_start: int
    original_end: int
    target_start: int
    target_end: int
    similarity: float
    original_text: str
    target_text: str


class LCSFinder:
    def find_lcs(self, text1: str, text2: str) -> Tuple[str, List[Tuple[int, int]]]:
        m, n = len(text1), len(text2)
        dp = [[0] * (n + 1) for _ in range(m + 1)]

        for i in range(1, m + 1):
            for j in range(1, n + 1):
                if text1[i - 1] == text2[j - 1]:
                    dp[i][j] = dp[i - 1][j - 1] + 1
                else:
                    dp[i][j] = max(dp[i - 1][j], dp[i][j - 1])

        lcs = []
        i, j = m, n
        positions = []

        while i > 0 and j > 0:
            if text1[i - 1] == text2[j - 1]:
                lcs.append(text1[i - 1])
                positions.append((i - 1, j - 1))
                i -= 1
                j -= 1
            elif dp[i - 1][j] > dp[i][j - 1]:
                i -= 1
            else:
                j -= 1

        lcs.reverse()
        positions.reverse()
        return "".join(lcs), positions

    def find_similar_sections(
        self, text1: str, text2: str, min_length: int = 10
    ) -> List[SimilarityMatch]:
        matches = []
        match_id = 0

        sentences1 = self._split_to_sentences(text1)
        sentences2 = self._split_to_sentences(text2)

        for i, sent1 in enumerate(sentences1):
            for j, sent2 in enumerate(sentences2):
                if len(sent1) < min_length or len(sent2) < min_length:
                    continue

                similarity = self._calculate_similarity(sent1, sent2)

                if similarity >= 70:
                    match_id += 1
                    matches.append(
                        SimilarityMatch(
                            id=f"match_{match_id}",
                            match_type=self._classify_match(similarity),
                            original_start=i,
                            original_end=i + 1,
                            target_start=j,
                            target_end=j + 1,
                            similarity=similarity,
                            original_text=sent1[:100],
                            target_text=sent2[:100],
                        )
                    )

        return sorted(matches, key=lambda x: x.similarity, reverse=True)

    def _split_to_sentences(self, text: str) -> List[str]:
        import re

        sentences = re.split(r"(?<=[.!?])\s+", text)
        return [s.strip() for s in sentences if s.strip()]

    def _calculate_similarity(self, s1: str, s2: str) -> float:
        from .similarity import SimilarityCalculator

        calc = SimilarityCalculator()
        return calc.levenshtein_similarity(s1, s2)

    def _classify_match(self, similarity: float) -> str:
        if similarity >= 95:
            return "identical"
        elif similarity >= 80:
            return "similar"
        elif similarity >= 70:
            return "paraphrased"
        else:
            return "suspected"
