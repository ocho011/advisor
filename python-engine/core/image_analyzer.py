from typing import Dict, List, Any, Optional
from dataclasses import dataclass, asdict
import numpy as np
from .image_preprocessor import ImagePreprocessor
from .image_similarity import ImageSimilarityCalculator


@dataclass
class ImageAnalysisResult:
    success: bool
    similarity: float
    algorithm_results: Dict[str, float]
    matches: List[Dict[str, Any]]
    original_size: tuple
    target_size: tuple
    error: Optional[str] = None


class ImageAnalyzer:
    def __init__(self):
        self.preprocessor = ImagePreprocessor()
        self.similarity_calc = ImageSimilarityCalculator()

    def analyze(self, original_path: str, target_path: str) -> ImageAnalysisResult:
        try:
            original = self.preprocessor.load_image(original_path)
            target = self.preprocessor.load_image(target_path)

            if original is None or target is None:
                return ImageAnalysisResult(
                    success=False,
                    similarity=0.0,
                    algorithm_results={},
                    matches=[],
                    original_size=(0, 0),
                    target_size=(0, 0),
                    error="Failed to load one or both images",
                )

            original_size = (original.shape[1], original.shape[0])
            target_size = (target.shape[1], target.shape[0])

            original_processed = self.preprocessor.preprocess(original)
            target_processed = self.preprocessor.preprocess(target)

            similarity_results = self.similarity_calc.calculate_weighted_similarity(
                original_processed, target_processed
            )

            return ImageAnalysisResult(
                success=True,
                similarity=similarity_results["overall"],
                algorithm_results={
                    "perceptual_hash": similarity_results["perceptual_hash"],
                    "ssim": similarity_results["ssim"],
                    "histogram": similarity_results["histogram"],
                    "feature_matching": similarity_results["feature_matching"],
                },
                matches=[],
                original_size=original_size,
                target_size=target_size,
            )

        except Exception as e:
            return ImageAnalysisResult(
                success=False,
                similarity=0.0,
                algorithm_results={},
                matches=[],
                original_size=(0, 0),
                target_size=(0, 0),
                error=str(e),
            )
