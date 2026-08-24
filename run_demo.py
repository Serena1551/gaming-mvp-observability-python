import os

from src.game_observability import AssetSubmission, route_submission
from src.infrai_client import InfraiClient


if __name__ == "__main__":
    if "INFRAI_API_KEY" not in os.environ:
        raise SystemExit("Set INFRAI_API_KEY before running the demo")
    result = route_submission(
        AssetSubmission("player-17", "asset-204", "spring-event", 0.93),
        InfraiClient(),
    )
    print({"asset_id": "asset-204", "decision": result})
