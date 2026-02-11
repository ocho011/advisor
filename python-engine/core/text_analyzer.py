from typing import Dict, List, Any, Optional
from dataclasses import dataclass, asdict
from .preprocessor import TextPreprocessor
from .similarity import SimilarityCalculator
from .lcs import LCSFinder, SimilarityMatch


@dataclass
class TextAnalysisResult:
    success: bool
    similarity: float
    algorithm_results: Dict[str, float]
    matches: List[Dict[str, Any]]
    original_length: int
    target_length: int
    error: Optional[str] = None


class TextAnalyzer:
    def __init__(self):
        self.preprocessor = TextPreprocessor()
        self.similarity_calc = SimilarityCalculator()
        self.lcs_finder = LCSFinder()

    def analyze(self, original: str, target: str) -> TextAnalysisResult:
        try:
            original_processed = self.preprocessor.preprocess(original)
            target_processed = self.preprocessor.preprocess(target)

            tokens1 = self.preprocessor.tokenize(original)
            tokens2 = self.preprocessor.tokenize(target)

            similarity_results = self.similarity_calc.calculate_weighted_similarity(
                original_processed, target_processed, tokens1, tokens2
            )

            matches = self.lcs_finder.find_similar_sections(original, target)

            return TextAnalysisResult(
                success=True,
                similarity=similarity_results["overall"],
                algorithm_results={
                    "levenshtein": similarity_results["levenshtein"],
                    "cosine": similarity_results["cosine"],
                    "jaccard": similarity_results["jaccard"],
                    "sequence": similarity_results["sequence"],
                },
                matches=[asdict(m) for m in matches[:10]],
                original_length=len(original),
                target_length=len(target),
            )

        except Exception as e:
            return TextAnalysisResult(
                success=False,
                similarity=0.0,
                algorithm_results={},
                matches=[],
                original_length=0,
                target_length=0,
                error=str(e),
            )
