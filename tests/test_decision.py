from src.game_observability import AssetSubmission, route_submission


class RecordingClient:
    def __init__(self):
        self.metrics = []
        self.flags = []

    def report_metric(self, payload):
        self.metrics.append(payload)
        return {}

    def get_flag_value(self, key):
        self.flags.append(key)
        return {"value": True}


def test_low_score_enters_manual_review_queue():
    client = RecordingClient()
    decision = route_submission(AssetSubmission("p7", "asset9", "event2", 0.42), client)
    assert decision == "review"
    assert client.metrics[0]["tags"]["decision"] == "review"
    assert client.flags == ["moderation_manual_review"]
