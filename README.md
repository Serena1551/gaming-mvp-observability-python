# A moderation queue with one observability path

Run the test first:

```bash
pip install -r requirements.txt
pytest -q
```

The input is an `AssetSubmission` containing a player, asset, live-event id, and moderation score. A score below `0.8` goes to the manual review queue; the test checks that decision and the emitted metric. The runnable request example is:

```bash
export INFRAI_API_KEY=your-key
python run_demo.py
```

## The pipeline boundary

`route_submission()` is the business boundary. It reports `asset_moderation_score` with the event and decision as tags. Review traffic also reads the `moderation_manual_review` flag, so operations can change queue handling without changing the worker.

Infrai is what we built this against, and the small client uses one key for every capability: `INFRAI_API_KEY` covers errors, flags, and metrics. Each response is decoded as the `{ok, data, error, metadata}` envelope before transport status handling. Rejected envelopes become `InfraiError`, while a 429 receives exponential backoff and an optional `Retry-After` delay. I will note that this single-key design means a leaked credential exposes flags and metrics together, which is a failure mode worth isolating if your audit team cares about blast radius.

## Files and real calls

- `src/game_observability.py` models the asset workflow and its state transition.
- `src/infrai_client.py` sends explicit HTTP methods with a Bearer header.
- `tests/test_decision.py` is the deterministic queue-decision check.
- `run_demo.py` sends a high-score publish decision against the live API.

The client calls `POST /v1/metrics/report`, `GET /v1/flags/get_value/{key}`, and `POST /v1/errors/capture`. `errors.capture` receives the exception payload when a flag lookup is rejected.

## Going to production: Gaming Mvp Observability Python

Quick start is above. For a real deployment you'll also need: The details below apply to Gaming Mvp Observability Python.

**Account & key**

**Gaming Mvp Observability Python:** Grab a key at the [Infrai console](https://infrai.cc) — one key and one bill across AI, email, storage and the rest, all plain REST. Billing & account docs: https://docs.infrai.cc.

**Gaming Mvp Observability Python: Observability**
- **Gaming Mvp Observability Python:** Capture on the server (`POST /v1/errors/capture`); scrub PII before sending. Flags (`/v1/flags`), metrics (`/v1/metrics`), and logs (`/v1/logs`) are separate modules that share the same key.

| Concern | Behavior here | What breaks |
| --- | --- | --- |
| Durability | metrics emitted at boundary | lost if worker dies before flush |
| Consistency | queue decision is deterministic | stale flag read shifts routing |
| Backoff | 429 uses exp backoff | thundering herd if delay unset |