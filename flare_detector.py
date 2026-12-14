
import numpy as np
import pandas as pd


class FlareDetector:
    """
    Demonstration X-ray intensity threshold detector.

    Uses median + 3 * 1.4826 * MAD.
    Input values are simulated unless a real dataset is loaded.
    """

    def __init__(self):
        self.data = None
        self.baseline = 0
        self.mad = 0
        self.threshold = 0
        self.results = None

    def load_demo_data(self):
        """Load the sample dataset from the project guide."""

        data = {
            "Time": range(1, 16),
            "Intensity": [
                10, 11, 10, 12, 11,
                13, 12, 14, 60, 85,
                70, 15, 12, 11, 10
            ]
        }

        self.data = pd.DataFrame(data)
        return self.data

    def analyze(self, data=None):
        """Calculate the threshold and flag unusual readings."""

        if data is not None:
            self.data = data.copy()

        if self.data is None or self.data.empty:
            raise ValueError("No X-ray intensity data available.")

        if "Time" not in self.data or "Intensity" not in self.data:
            raise ValueError("Dataset must contain Time and Intensity columns.")

        if self.data["Intensity"].isna().any():
            raise ValueError("Intensity data contains missing values.")

        if not np.isfinite(self.data["Intensity"]).all():
            raise ValueError("Intensity data contains invalid values.")

        # Estimate background using the median
        self.baseline = self.data["Intensity"].median()

        # Median Absolute Deviation
        self.mad = (
            self.data["Intensity"] - self.baseline
        ).abs().median()

        # Robust statistical threshold
        self.threshold = (
            self.baseline + 3 * 1.4826 * self.mad
        )

        # Flag readings above threshold
        self.results = self.data.copy()
        self.results["Possible_Flare"] = (
            self.results["Intensity"] > self.threshold
        )

        return self.results

    def get_summary(self):
        """Return analysis results for the dashboard."""

        if self.results is None:
            return None

        flagged = self.results[
            self.results["Possible_Flare"]
        ]

        return {
            "background": round(float(self.baseline), 2),
            "mad": round(float(self.mad), 2),
            "threshold": round(float(self.threshold), 2),
            "flagged_count": len(flagged),
            "total_readings": len(self.results),
            "status": (
                "POSSIBLE FLARE-LIKE INCREASE DETECTED"
                if len(flagged) > 0
                else "NO THRESHOLD CROSSING DETECTED"
            )
        }
