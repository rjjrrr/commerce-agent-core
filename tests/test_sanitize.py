from commerce_agent_core import sanitize_evidence


def test_sanitize_evidence_redacts_fields_and_text() -> None:
    value = sanitize_evidence({"api_key": "x", "nested": ["token=abc", {"safe": 1}]})
    assert value == {"api_key": "[REDACTED]", "nested": ["token=[REDACTED]", {"safe": 1}]}
