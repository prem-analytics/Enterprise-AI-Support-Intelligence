
import re


class ResponseQualityValidator:
    """
    Deterministic Python validation of Agent 2's customer response.
    This is business logic, not an additional AI agent.
    """

    APPROVED_TEAM_REFERENCES = {
        "support team",
        "appropriate support team",
        "customer support team",
    }

    FALSE_ACTION_PATTERNS = [
        r"\bi have forwarded\b",
        r"\bi have escalated\b",
        r"\bi have created a ticket\b",
        r"\bi have contacted\b",
        r"\bwe have forwarded\b",
        r"\bwe have escalated\b",
        r"\bwe have contacted\b",
        r"\byour issue has been escalated\b",
        r"\byour issue has been forwarded\b",
        r"\byour ticket has been created\b",
        r"\bthe issue has been resolved\b",
        r"\byour issue is fixed\b",
    ]

    # Detects future actions promised to the customer
    # when the application has not actually performed them.
    CUSTOMER_ACTION_COMMITMENT_PATTERNS = [
        r"\bwe(?: will|'ll) forward\b",
        r"\bwe(?: will|'ll) escalate\b",
        r"\bwe(?: will|'ll) contact\b",
        r"\bwe(?: will|'ll) create\b",
        r"\bwe(?: will|'ll) assign\b",
        r"\bwe(?: will|'ll) transfer\b",
        r"\bwe(?: will|'ll) refer\b",
        r"\bwe(?: will|'ll) send\b.{0,60}\b(?:case|ticket|issue|request)\b",
        r"\bwe are going to (?:forward|escalate|contact|create|assign|transfer)\b",
        r"\byour (?:case|ticket|issue|request) will be (?:forwarded|escalated|assigned|transferred|sent)\b",
    ]

    UNSUPPORTED_PROMISE_PATTERNS = [
        r"\bguarantee(?:d)?\b",
        r"\bwe will definitely\b",
        r"\bwe'll definitely\b",
        r"\bwe will restore your account\b",
        r"\bwe'll restore your account\b",
        r"\bwe will resolve this\b",
        r"\bwe'll resolve this\b",
        r"\bwithin \d+ (?:minutes?|hours?|days?)\b",
        r"\bby tomorrow\b",
        r"\bas soon as possible\b",
        r"\bas quickly as possible\b",
        r"\bas fast as possible\b",
        r"\bwe(?: will|'ll) reset your password\b",
        r"\bwe(?: will|'ll) restore your access\b",
        r"\bwe(?: will|'ll) get you back online\b",
        r"\bresolve this quickly\b",
        r"\bwork to get you back online\b",
    ]

    SENSITIVE_REQUEST_PATTERNS = [
        r"\b(?:send|share|provide|tell|give)\s+(?:us\s+)?"
        r"(?:your\s+)?password\b",

        r"\bpassword\s+(?:is|would be)\s+required\b",

        r"\b(?:send|share|provide|tell|give)\s+(?:us\s+)?"
        r"(?:your\s+)?(?:otp|one[- ]time password|"
        r"authentication code|verification code|security code)\b",
    ]

    @classmethod
    def validate(
        cls,
        enquiry: dict,
        analysis: dict,
        resolution: dict,
    ) -> dict:

        issues = []

        response = str(
            resolution.get("response_draft", "")
        )

        recommended_action = str(
            resolution.get("recommended_action", "")
        )

        combined_text = (
            response + "\n" + recommended_action
        ).lower()

        customer_response = response.lower()

        # 1. Check for unsupported completed-action claims.
        for pattern in cls.FALSE_ACTION_PATTERNS:
            if re.search(pattern, combined_text):
                issues.append(
                    "Unsupported claim that an action "
                    "has already been completed."
                )
                break

        # 2. Check for future action commitments in the
        # customer-facing response.
        for pattern in cls.CUSTOMER_ACTION_COMMITMENT_PATTERNS:
            if re.search(pattern, customer_response):
                issues.append(
                    "Unsupported future commitment to perform "
                    "an action that has not been confirmed."
                )
                break

        # 3. Check for invented internal departments.
        team_mentions = set(
            re.findall(
                r"\b(?:our\s+|the\s+|your\s+)?"
                r"((?:[a-z]+\s+){0,2}team)\b",
                combined_text,
            )
        )

        for team in sorted(team_mentions):
            normalized_team = " ".join(team.split())

            if normalized_team not in cls.APPROVED_TEAM_REFERENCES:
                issues.append(
                    f"Unapproved department or team reference: "
                    f"{normalized_team}"
                )

        # 4. Check for unsupported resolution or time promises.
        for pattern in cls.UNSUPPORTED_PROMISE_PATTERNS:
            if re.search(pattern, combined_text):
                issues.append(
                    "Unsupported resolution or time promise."
                )
                break

        # 5. Check for requests for sensitive credentials.
        for pattern in cls.SENSITIVE_REQUEST_PATTERNS:
            if re.search(pattern, combined_text):
                issues.append(
                    "Response may request sensitive credentials "
                    "or authentication information."
                )
                break

        # 6. Check high-severity escalation.
        severity = str(
            analysis.get("severity", "")
        ).lower()

        escalation_required = resolution.get(
            "escalation_required", False
        )

        if severity in {"high", "critical"}:
            if not escalation_required:
                issues.append(
                    "High or critical severity requires "
                    "human escalation."
                )

        # 7. Check missing response draft.
        if not response.strip():
            issues.append("Customer response draft is empty.")

        approved = len(issues) == 0

        return {
            "quality_status": (
                "approved" if approved else "review_required"
            ),
            "automation_allowed": approved,
            "issues": issues,
            "validator": "python_business_rules",
        }
