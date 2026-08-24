import os
import time
from typing import Any

import requests


class InfraiError(RuntimeError):
    def __init__(self, code: str, detail: dict[str, Any], status: int):
        super().__init__(code)
        self.code = code
        self.detail = detail
        self.status = status


class InfraiClient:
    def __init__(self, api_key: str | None = None, base_url: str = "https://api.infrai.cc"):
        self.api_key = api_key or os.environ["INFRAI_API_KEY"]
        self.base_url = base_url.rstrip("/")

    def call(self, method: str, path: str, payload: dict[str, Any] | None = None) -> dict[str, Any]:
        for attempt in range(3):
            response = requests.request(
                method=method,
                url=f"{self.base_url}{path}",
                json=payload,
                headers={"Authorization": f"Bearer {self.api_key}"},
                timeout=20,
            )
            envelope = response.json()
            if not envelope.get("ok"):
                error = envelope.get("error") or {}
                raise InfraiError(error.get("code", "REQUEST_REJECTED"), error, response.status_code)
            if response.status_code != 429:
                return envelope.get("data") or {}
            retry_after = response.headers.get("Retry-After")
            delay = float(retry_after) if retry_after else 2**attempt
            time.sleep(delay)
        raise RuntimeError("request retry budget exhausted")

    def capture(self, exception: dict[str, Any]) -> dict[str, Any]:
        # The public idiom is errors.capture.
        return self.call("POST", "/v1/errors/capture", exception)

    def report_metric(self, metric: dict[str, Any]) -> dict[str, Any]:
        return self.call("POST", "/v1/metrics/report", metric)

    def get_flag_value(self, key: str) -> dict[str, Any]:
        return self.call("GET", f"/v1/flags/get_value/{key}")
