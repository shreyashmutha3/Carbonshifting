import pytest
from backend.vision.object_detector import ObjectDetector
from backend.vision.ocr_service import OCRService
from backend.vision.revision_detector import RevisionDetector
from backend.vision.vision_pipeline import VisionPipeline

def test_object_detector():
    detector = ObjectDetector()
    objects = detector.detect_objects("mock.png")
    assert len(objects) == 2
    assert "Transformer" in [obj["object_type"] for obj in objects]

def test_ocr_service():
    ocr = OCRService()
    text = ocr.extract_annotations("mock.png")
    assert len(text) == 3
    assert "Revision 2" in [t["text_content"] for t in text]

def test_revision_detector():
    rev = RevisionDetector()
    diff = rev.compare({"old": True}, {"new": True})
    assert len(diff["added_objects"]) == 1
    assert len(diff["changed_notes"]) == 1

def test_vision_pipeline():
    pipeline = VisionPipeline()
    result = pipeline.process_drawing("mock.png")
    
    assert "objects" in result
    assert "annotations" in result
    assert "parsed_structure" in result
    assert "validation_report" in result
    assert result["validation_report"]["status"] == "Warning"
