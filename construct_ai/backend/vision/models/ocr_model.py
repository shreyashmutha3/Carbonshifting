import logging
from typing import List, Dict, Any

logger = logging.getLogger(__name__)

class OCRModel:
    """
    Mock implementation of OCR (Tesseract / EasyOCR).
    """
    def __init__(self):
        logger.info("OCR Model loaded successfully.")

    def extract_text(self, image_path: str) -> List[Dict[str, Any]]:
        logger.info(f"Running OCR on {image_path}")
        return [
            {"text_content": "Revision 2", "annotation_type": "Revision"},
            {"text_content": "Project Alpha Substation", "annotation_type": "Project Name"},
            {"text_content": "T-101", "annotation_type": "Equipment Tag"}
        ]
