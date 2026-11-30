
from backend.app.schemas import CustomerAnalysis


class PriorityEngine:

    PRIORITY_MAP = {
        "low": "low",
        "medium": "medium",
        "high": "high",
        "critical": "critical"
    }

    def calculate_priority(
        self,
        analysis: CustomerAnalysis
    ) -> str:

        # Agent severity is the primary input.
        # Agent's recommended_priority remains advisory.
        severity = analysis.severity.lower()

        return self.PRIORITY_MAP.get(
            severity,
            "high"
        )
