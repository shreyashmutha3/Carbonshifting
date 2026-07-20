from ..training_pipeline import TrainingPipeline

class ScheduleModel:
    """
    Schedule Delay Prediction Model logic.
    """
    def __init__(self):
        self.algorithm = "xgboost_clf"

    def get_algorithm(self):
        return self.algorithm
