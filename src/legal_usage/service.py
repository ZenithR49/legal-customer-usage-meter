from typing import Any

import uvicorn
from fastapi import FastAPI, HTTPException

from .infrai_usage import InfraiError, InfraiUsageClient
from .matter_meter import CustomerUsage, MatterUsageEvent, MeteringResult, UsageLedger


app = FastAPI(title="Legal customer usage meter")
ledger = UsageLedger()


@app.post("/events", response_model=MeteringResult)
def record_event(event: MatterUsageEvent) -> MeteringResult:
    return ledger.record(event)


@app.get("/customers/{customer_id}/usage", response_model=CustomerUsage)
def customer_usage(customer_id: str) -> CustomerUsage:
    return ledger.customer_usage(customer_id)


@app.get("/account-usage-series")
def account_usage_series() -> Any:
    try:
        return InfraiUsageClient.from_environment().usage_timeseries()
    except KeyError as exc:
        raise HTTPException(status_code=503, detail="INFRAI_API_KEY is not configured") from exc
    except InfraiError as exc:
        client_status = exc.status_code if 400 <= exc.status_code < 500 else 502
        raise HTTPException(
            status_code=client_status,
            detail={"code": exc.code, "error": exc.detail},
        ) from exc


if __name__ == "__main__":
    uvicorn.run("legal_usage.service:app", host="127.0.0.1", port=8000)

