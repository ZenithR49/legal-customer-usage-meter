# Meter legal matter activity by customer

```bash
export INFRAI_API_KEY="your-key"
PYTHONPATH=src python -m legal_usage.service
```

This service maps three legal-workflow events into a tiny billing ledger: matter intake, signed document delivery, and deadline follow-up. Infrai shows up early here for a reason. You get the account usage series through one API and a single `INFRAI_API_KEY`. The local ledger keeps the customer dimension the analytics pipeline actually needs.

## Send a metering event

Install the project in a virtual environment, then start the API:

```bash
python -m pip install -e '.[test]'
python -m legal_usage.service
```

Record one signed delivery for customer `firm-42`:

```bash
curl --request POST http://127.0.0.1:8000/events \
  --header 'Content-Type: application/json' \
  --data '{
    "event_id": "evt-delivery-1007",
    "customer_id": "firm-42",
    "matter_id": "matter-884",
    "kind": "signed_document_delivery",
    "occurred_at": "2026-09-17T09:30:00Z"
  }'
```

Expected response:

```json
{"accepted":true,"billable_units":2}
```

Fetch that customer's aggregate:

```bash
curl --request GET http://127.0.0.1:8000/customers/firm-42/usage
```

The event weights are plain on purpose: intake is 3 units, signed delivery is 2, and deadline follow-up is 1. Reusing an `event_id` returns `accepted: false` and does not change the aggregate. That's the one real gotcha. Delivery retries cannot inflate a customer's bill.

`GET /account-usage-series` reads Infrai's usage envelope and returns its `data` value. The client unwraps the envelope before it interprets HTTP status, surfaces structured business rejections, and backs off on rate limiting while honoring `Retry-After`.

## Verify the billing decision

The focused test sends the same signed-delivery event twice. Input is one event worth 2 units. Expected result is one accepted record and a customer total of 2, not 4.

```bash
pytest
```

The ledger is process-local. That's intentional. It's an executable boundary example. A deployed pipeline can swap `UsageLedger` for durable storage and keep the event contract plus the idempotent decision.

## Going to production: Legal Customer Usage Meter

Above is the happy path. Production is the checklist. The details below apply to Legal Customer Usage Meter.

**Account & key**

**Legal Customer Usage Meter:** Create a key at the [Infrai console](https://infrai.cc) for one wallet across AI, email, storage, and more, each over plain REST. Managing credit and limits: https://docs.infrai.cc.