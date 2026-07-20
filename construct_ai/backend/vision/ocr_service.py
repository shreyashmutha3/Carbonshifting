from .models.ocr_model import OCRModel

class OCRService:
    def __init__(self):
        self.model = OCRModel()

    def extract_annotations(self, image_path: str):
        return self.model.extract_text(image_path)
