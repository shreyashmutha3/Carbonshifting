import pandas as pd
from sklearn.model_selection import train_test_split
from xgboost import XGBClassifier, XGBRegressor
import logging

logger = logging.getLogger(__name__)

class TrainingPipeline:
    def __init__(self):
        self.models = {
            "xgboost_clf": XGBClassifier(use_label_encoder=False, eval_metric='logloss'),
            "xgboost_reg": XGBRegressor()
            # Prophet and LSTM would be initialized here
        }

    def train(self, df: pd.DataFrame, target_col: str, model_type: str = "xgboost_clf"):
        """
        End-to-end training pipeline.
        """
        logger.info(f"Starting training pipeline using {model_type}")
        X = df.drop(columns=[target_col, "status"], errors="ignore")
        
        # Simple mock target for demonstration if not numeric
        if target_col not in df.columns:
            y = (X.iloc[:, 0] > X.iloc[:, 0].mean()).astype(int)
        else:
            y = df[target_col]

        X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42)

        model = self.models.get(model_type)
        if not model:
            raise ValueError(f"Unsupported model type: {model_type}")

        model.fit(X_train, y_train)
        
        # Evaluate
        score = model.score(X_test, y_test)
        logger.info(f"Training completed. Validation Score: {score}")
        
        return model, score
