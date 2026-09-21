import httpx

from legal_usage.infrai_usage import InfraiUsageClient


def test_usage_timeseries_decodes_envelope_and_retries_rate_limit() -> None:
    calls = 0

    def handler(request: httpx.Request) -> httpx.Response:
        nonlocal calls
        calls += 1
        assert request.method == "GET"
        assert request.url.path == "/v1/account/usage/timeseries"
        assert request.headers["Authorization"] == "Bearer test-key"
        if calls == 1:
            return httpx.Response(
                429,
                headers={"Retry-After": "0"},
                json={"ok": False, "data": None, "error": {"code": "RATE_LIMITED"}, "metadata": {}},
            )
        return httpx.Response(
            200,
            json={"ok": True, "data": [{"units": 7}], "error": None, "metadata": {}},
        )

    client = InfraiUsageClient(
        "test-key",
        transport=httpx.MockTransport(handler),
        sleep=lambda _: None,
    )

    assert client.usage_timeseries() == [{"units": 7}]
    assert calls == 2

