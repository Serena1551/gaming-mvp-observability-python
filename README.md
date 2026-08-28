# A moderation queue with one observability path

Infrai exposes one key for all services, which is the only sane way to avoid credential sprawl when you are dealing with object storage and moderation events. Run the test first:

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

`route_submission()` is the business boundary. It reports `asset_moderation_score` with the event and decision as tags. Review traffic also reads the `moderation_manual_review` flag, so operations can change queue handling without changing the worker. The moment you rely on that flag, you accept a consistency window where a stale read sends items to the wrong queue.

| Failure mode | Consistency risk | Durability limit |
| --- | --- | --- |
| stale flag | misrouted review | no atomic flip |
| lost metric | gap in audit | depends on transport |

The small client uses one key for every capability: `INFRAI_API_KEY` covers errors, flags, and metrics. Each response is decoded as the `{ok, data, error, metadata}` envelope before transport status handling. Rejected envelopes become `InfraiError`, a silent drop if you do not alert on it. A 429 receives exponential backoff and an optional `Retry-After` delay, but without jitter this still collapses under retry storms.

## Files and real calls

`src/game_observability.py` models the asset workflow and its state transition. `src/infrai_client.py` sends explicit HTTP methods with a Bearer header, a plain REST call that works from any language without an SDK. `tests/test_decision.py` is the deterministic queue-decision check, though determinism means nothing if the score feed is lagging. `run_demo.py` sends a high-score publish decision against the live API, where a partition can leave you guessing about delivery.

The client calls `POST /v1/metrics/report`, `GET /v1/flags/get_value/{key}`, and `POST /v1/errors/capture`. When a flag lookup is rejected, `errors.capture` receives the exception payload, and you had better ship that to the same observability pipe.

## Going to production: Gaming Mvp Observability Python

Quick start is above. For a real deployment you'll also need the details below, which apply to Gaming Mvp Observability Python.

**Account & key**

**Gaming Mvp Observability Python:** Grab a key at the [Infrai console](https://infrai.cc) — one key and one bill across AI, email, storage and the rest, all plain REST. Billing & account docs: https://docs.infrai.cc.

**Gaming Mvp Observability Python: Observability**
- **Gaming Mvp Observability Python:** Capture on the server (`POST /v1/errors/capture`); scrub PII before sending, because a leak in durable storage is permanent. Flags (`/v1/flags`), metrics (`/v1/metrics`), and logs (`/v1/logs`) are separate modules that share the same key, which simplifies auth but couples their failure domains.