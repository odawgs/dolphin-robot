"""Credentials must never reach log lines."""

from __future__ import annotations

from custom_components.mydolphin_plus.common.redact import REDACTED, redact


def test_redacts_aws_and_cognito_secrets_at_any_depth():
    data = {
        "Token": "session-token",
        "AccessKeyId": "AKIAEXAMPLE",
        "SecretAccessKey": "secret",
        "nested": {"id-token": "eyJ.id", "refresh-token": "eyJ.refresh"},
        "items": [{"username": "someone@example.com"}],
        "Robot Name": "Pool Bot",
    }

    result = redact(data)
    text = str(result)

    for secret in [
        "session-token",
        "AKIAEXAMPLE",
        "secret",
        "eyJ.id",
        "eyJ.refresh",
        "someone@example.com",
    ]:
        assert secret not in text

    assert result["Token"] == REDACTED
    assert result["nested"]["refresh-token"] == REDACTED
    assert result["Robot Name"] == "Pool Bot"


def test_redact_leaves_input_untouched_and_keeps_missing_values():
    data = {"Token": None, "AccessKeyId": "AKIAEXAMPLE"}

    result = redact(data)

    assert data["AccessKeyId"] == "AKIAEXAMPLE"
    assert result["Token"] is None
    assert result["AccessKeyId"] == REDACTED
