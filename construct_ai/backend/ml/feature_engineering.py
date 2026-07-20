import pandas as pd

class FeatureEngineering:
    @staticmethod
    def generate_task_features(df: pd.DataFrame) -> pd.DataFrame:
        """
        Generates task level features like Variance, Critical Path Flag.
        """
        if "duration" in df.columns:
            df["expected_duration"] = df["duration"] * 0.9
            df["schedule_variance"] = df["duration"] - df["expected_duration"]
            df["is_critical"] = df["duration"] > 8
        return df

    @staticmethod
    def generate_vendor_features(df: pd.DataFrame) -> pd.DataFrame:
        """
        Generates vendor level features.
        """
        if "reliability_score" in df.columns:
            df["vendor_delay_prob"] = (100 - df["reliability_score"]) / 100.0
        return df
