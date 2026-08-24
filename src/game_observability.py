from dataclasses import dataclass
from typing import Any

from .infrai_client import InfraiClient, InfraiError


@dataclass(frozen=True)
class AssetSubmission:
    player_id: str
    asset_id: str
    event_id: str
    moderation_score: float


def route_submission(submission: AssetSubmission, client: InfraiClient) -> str:
    """Return the queue decision and publish the two useful MVP signals."""
    decision = "review" if submission.moderation_score < 0.8 else "publish"
    client.report_metric({
        "name": "asset_moderation_score",
        "value": submission.moderation_score,
        "type": "gauge",
        "tags": {"event_id": submission.event_id, "decision": decision},
    })
    if decision == "review":
        try:
            client.get_flag_value("moderation_manual_review")
        except InfraiError as exc:
            client.capture({
                "title": "moderation flag lookup failed",
                "message": str(exc),
                "exception": {"type": type(exc).__name__, "message": str(exc)},
            })
    return decision
