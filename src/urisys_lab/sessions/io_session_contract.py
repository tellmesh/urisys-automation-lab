"""Explicit-session I/O and URT window contract for automation lab (LAB-02).

Click, speech, OCR, output, and sensor events require an explicit session,
preserve URT window + latency, isolate users, and forbid raw keys/voice in logs.
"""

from __future__ import annotations

from typing import Any, Mapping

IO_SESSION_SCHEMA = "tellmesh.urisys-lab.io-session/v1"
VALID_MODALITIES: frozenset[str] = frozenset({"click", "speech", "ocr", "output", "sensor"})
FORBIDDEN_LOG_KEYS: frozenset[str] = frozenset(
    {"raw_keys", "raw_keystrokes", "keystrokes", "raw_voice", "audio_pcm", "voice_bytes", "password"}
)


def record_lab_io_event(
    *,
    session_id: str | None,
    user_id: str,
    target_user_id: str,
    modality: str,
    urt_window_start_us: int,
    urt_window_end_us: int,
    latency_ms: float,
    payload: Mapping[str, Any],
) -> dict[str, Any]:
    """Validate and redact an automation lab I/O event fail-closed."""
    if not isinstance(session_id, str) or not session_id.strip():
        raise ValueError("explicit session_id is required for lab I/O events")
    if not isinstance(user_id, str) or not user_id.strip():
        raise ValueError("user_id is required")
    if user_id != target_user_id:
        raise ValueError("multi-user isolation violation: cross-user event rejected")
    if modality not in VALID_MODALITIES:
        raise ValueError(f"unsupported modality: {modality!r}")
    if urt_window_start_us > urt_window_end_us:
        raise ValueError("URT context window requires start <= end")
    if latency_ms < 0:
        raise ValueError("latency_ms must be non-negative")

    for key in payload:
        if str(key).lower() in FORBIDDEN_LOG_KEYS:
            raise ValueError(f"raw secret/voice field forbidden in logs: {key!r}")

    return {
        "schema": IO_SESSION_SCHEMA,
        "session_id": session_id.strip(),
        "user_id": user_id.strip(),
        "modality": modality,
        "urt_window_us": [urt_window_start_us, urt_window_end_us],
        "latency_ms": float(latency_ms),
        "raw_sensitive_logged": False,
        "payload": dict(payload),
        "deployment_verified": False,
    }
