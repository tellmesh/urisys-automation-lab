"""Tests for LAB-02 explicit-session I/O and URT window contract."""

import pytest

from urisys_lab.sessions.io_session_contract import VALID_MODALITIES, record_lab_io_event


def test_accepts_explicit_isolated_session_for_all_modalities():
    for modality in sorted(VALID_MODALITIES):
        ev = record_lab_io_event(
            session_id="sess-001",
            user_id="alice",
            target_user_id="alice",
            modality=modality,
            urt_window_start_us=1000,
            urt_window_end_us=2000,
            latency_ms=12.5,
            payload={"summary": "ok"},
        )
        assert ev["raw_sensitive_logged"] is False
        assert ev["urt_window_us"] == [1000, 2000]
        assert ev["deployment_verified"] is False


def test_rejects_missing_session_cross_user_and_raw_voice_or_keys():
    with pytest.raises(ValueError, match="session_id"):
        record_lab_io_event(
            session_id=None, user_id="a", target_user_id="a", modality="click",
            urt_window_start_us=0, urt_window_end_us=1, latency_ms=1.0, payload={},
        )
    with pytest.raises(ValueError, match="multi-user isolation"):
        record_lab_io_event(
            session_id="s", user_id="alice", target_user_id="bob", modality="ocr",
            urt_window_start_us=0, urt_window_end_us=1, latency_ms=1.0, payload={},
        )
    for bad_key in ("raw_keys", "raw_voice"):
        with pytest.raises(ValueError, match="forbidden in logs"):
            record_lab_io_event(
                session_id="s", user_id="alice", target_user_id="alice", modality="speech",
                urt_window_start_us=0, urt_window_end_us=1, latency_ms=1.0, payload={bad_key: "x"},
            )
