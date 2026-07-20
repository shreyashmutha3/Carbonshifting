from .object_detector import ObjectDetector
from .ocr_service import OCRService
from .drawing_parser import DrawingParser
from .drawing_validator import DrawingValidator
from .revision_detector import RevisionDetector
from .inspection_image_analyzer import InspectionImageAnalyzer

class VisionPipeline:
    def __init__(self):
        self.detector = ObjectDetector()
        self.ocr = OCRService()
        self.parser = DrawingParser()
        self.validator = DrawingValidator()
        self.revision = RevisionDetector()
        self.inspection = InspectionImageAnalyzer()

    def process_drawing(self, image_path: str):
        objects = self.detector.detect_objects(image_path)
        annotations = self.ocr.extract_annotations(image_path)
        parsed = self.parser.parse(objects, annotations)
        validation = self.validator.validate(parsed)
        
        return {
            "objects": objects,
            "annotations": annotations,
            "parsed_structure": parsed,
            "validation_report": validation
        }

    def compare_drawings(self, old_path: str, new_path: str):
        old_data = self.process_drawing(old_path)["parsed_structure"]
        new_data = self.process_drawing(new_path)["parsed_structure"]
        return self.revision.compare(old_data, new_data)
        
    def process_inspection(self, image_path: str):
        return self.inspection.analyze(image_path)
