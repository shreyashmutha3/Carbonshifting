from .models.yolo_model import YOLOv11Model

class ObjectDetector:
    def __init__(self):
        self.model = YOLOv11Model()

    def detect_objects(self, image_path: str):
        return self.model.detect(image_path)
