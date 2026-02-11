import cv2
import numpy as np
from typing import Tuple, Optional
from PIL import Image
import io


class ImagePreprocessor:
    def __init__(self, target_size: Tuple[int, int] = (512, 512)):
        self.target_size = target_size

    def load_image(self, image_path: str) -> Optional[np.ndarray]:
        try:
            image = cv2.imread(image_path)
            if image is None:
                image = np.array(Image.open(image_path).convert("RGB"))
                image = cv2.cvtColor(image, cv2.COLOR_RGB2BGR)
            return image
        except Exception as e:
            print(f"Error loading image {image_path}: {e}")
            return None

    def preprocess(self, image: np.ndarray) -> np.ndarray:
        image = self._resize(image)
        image = self._normalize(image)
        return image

    def _resize(self, image: np.ndarray) -> np.ndarray:
        return cv2.resize(image, self.target_size, interpolation=cv2.INTER_AREA)

    def _normalize(self, image: np.ndarray) -> np.ndarray:
        return image.astype(np.float32) / 255.0

    def get_grayscale(self, image: np.ndarray) -> np.ndarray:
        if len(image.shape) == 3:
            return cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)
        return image

    def extract_color_histogram(self, image: np.ndarray, bins: int = 32) -> np.ndarray:
        if len(image.shape) == 2:
            image = cv2.cvtColor(image, cv2.COLOR_GRAY2BGR)

        hist = cv2.calcHist(
            [image], [0, 1, 2], None, [bins, bins, bins], [0, 256, 0, 256, 0, 256]
        )
        hist = cv2.normalize(hist, hist).flatten()
        return hist
