import cv2
import numpy as np
from typing import Dict
from skimage.metrics import structural_similarity as ssim
import imagehash
from PIL import Image


class ImageSimilarityCalculator:
    def calculate_perceptual_hash(
        self, image1: np.ndarray, image2: np.ndarray
    ) -> float:
        pil1 = Image.fromarray(cv2.cvtColor(image1.astype(np.uint8), cv2.COLOR_BGR2RGB))
        pil2 = Image.fromarray(cv2.cvtColor(image2.astype(np.uint8), cv2.COLOR_BGR2RGB))

        hash1 = imagehash.phash(pil1)
        hash2 = imagehash.phash(pil2)

        hash_diff = hash1 - hash2
        max_diff = 64
        similarity = max(0, (1 - hash_diff / max_diff) * 100)

        return similarity

    def calculate_ssim(self, image1: np.ndarray, image2: np.ndarray) -> float:
        gray1 = cv2.cvtColor(image1.astype(np.uint8), cv2.COLOR_BGR2GRAY)
        gray2 = cv2.cvtColor(image2.astype(np.uint8), cv2.COLOR_BGR2GRAY)

        score, _ = ssim(gray1, gray2, full=True)
        return score * 100

    def calculate_histogram_similarity(
        self, image1: np.ndarray, image2: np.ndarray
    ) -> float:
        hist1 = cv2.calcHist(
            [image1], [0, 1, 2], None, [8, 8, 8], [0, 256, 0, 256, 0, 256]
        )
        hist2 = cv2.calcHist(
            [image2], [0, 1, 2], None, [8, 8, 8], [0, 256, 0, 256, 0, 256]
        )

        hist1 = cv2.normalize(hist1, hist1).flatten()
        hist2 = cv2.normalize(hist2, hist2).flatten()

        correlation = cv2.compareHist(hist1, hist2, cv2.HISTCMP_CORREL)
        return max(0, correlation * 100)

    def calculate_feature_matching(
        self, image1: np.ndarray, image2: np.ndarray
    ) -> float:
        gray1 = cv2.cvtColor(image1.astype(np.uint8), cv2.COLOR_BGR2GRAY)
        gray2 = cv2.cvtColor(image2.astype(np.uint8), cv2.COLOR_BGR2GRAY)

        orb = cv2.ORB_create(nfeatures=500)
        kp1, des1 = orb.detectAndCompute(gray1, None)
        kp2, des2 = orb.detectAndCompute(gray2, None)

        if des1 is None or des2 is None:
            return 0.0

        bf = cv2.BFMatcher(cv2.NORM_HAMMING, crossCheck=True)
        matches = bf.match(des1, des2)

        if len(matches) == 0:
            return 0.0

        good_matches = [m for m in matches if m.distance < 50]
        similarity = (len(good_matches) / max(len(kp1), len(kp2))) * 100

        return min(similarity, 100)

    def calculate_weighted_similarity(
        self, image1: np.ndarray, image2: np.ndarray
    ) -> Dict[str, float]:
        perceptual = self.calculate_perceptual_hash(image1, image2)
        ssim_score = self.calculate_ssim(image1, image2)
        histogram = self.calculate_histogram_similarity(image1, image2)
        feature = self.calculate_feature_matching(image1, image2)

        weights = {
            "perceptual_hash": 0.30,
            "ssim": 0.30,
            "histogram": 0.20,
            "feature_matching": 0.20,
        }

        overall = (
            perceptual * weights["perceptual_hash"]
            + ssim_score * weights["ssim"]
            + histogram * weights["histogram"]
            + feature * weights["feature_matching"]
        )

        return {
            "overall": overall,
            "perceptual_hash": perceptual,
            "ssim": ssim_score,
            "histogram": histogram,
            "feature_matching": feature,
        }
