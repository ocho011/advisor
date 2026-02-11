from typing import Optional
import numpy as np


class OCREngine:
    def __init__(self):
        self.tesseract_available = self._check_tesseract()

    def _check_tesseract(self) -> bool:
        try:
            import pytesseract

            pytesseract.get_tesseract_version()
            return True
        except:
            return False

    def extract_text(self, image: np.ndarray) -> Optional[str]:
        if not self.tesseract_available:
            return None

        try:
            import pytesseract
            from PIL import Image

            if len(image.shape) == 3:
                image = cv2.cvtColor(image, cv2.COLOR_BGR2RGB)

            pil_image = Image.fromarray(image)

            text = pytesseract.image_to_string(pil_image, lang="kor+eng")

            return text.strip() if text.strip() else None

        except Exception as e:
            print(f"OCR Error: {e}")
            return None

    def extract_text_easyocr(self, image: np.ndarray) -> Optional[str]:
        try:
            import easyocr

            reader = easyocr.Reader(["ko", "en"])

            if len(image.shape) == 3 and image.shape[2] == 3:
                image_rgb = cv2.cvtColor(image, cv2.COLOR_BGR2RGB)
            else:
                image_rgb = image

            results = reader.readtext(image_rgb)

            text = " ".join([result[1] for result in results])

            return text.strip() if text.strip() else None

        except Exception as e:
            print(f"EasyOCR Error: {e}")
            return None


import cv2
