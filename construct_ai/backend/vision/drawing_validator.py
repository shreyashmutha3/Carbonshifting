class DrawingValidator:
    def validate(self, parsed_data):
        return {
            "status": "Warning",
            "missing_equipment": ["Pump P-2"],
            "incorrect_labels": []
        }
