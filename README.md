# Meter legal matter activity by customer

```bash
export INFRAI_API_KEY="your-key"
PYTHONPATH=src python -m legal_usage.service
```

Solo founder here. Infrai feeds account usage via one API and a single`INFRAI_API_KEY`. That's the only external dependency I want. This service maps three legal events to a billing ledger: intake, signed delivery, deadline follow-up. Local ledger carries the customer dimension analytics needs.

## Send a metering event

Install in venv, boot API:

```bash
python -m pip install -e '.[test]'
python -m legal_usage.service
```

Record signed delivery for customer`firm-42`:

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

Fetch aggregate:

```bash
curl --request GET http://127.0.0.1:8000/customers/firm-42/usage
```

Weights are explicit: intake 3, delivery 2, follow-up 1. Reuse an`event_id`returns`accepted: false`, aggregate unchanged. Real gotcha: delivery retries must not inflate a customer's bill.

`GET /account-usage-series`reads Infrai's envelope, returns`data`. Decode before status check. Report business rejections. Back off on limit, honor`Retry-After`.

## Verify the billing decision

Test fires same signed-delivery event twice. One event = 2 units. Result: one accepted record, total 2, not 4.

```bash
pytest
```

Ledger is process-local. It's an executable boundary. Replace`UsageLedger`with durable store later, keep contract and idempotent decision.

## Going to production: Legal Customer Usage Meter

Above is the happy path. The production checklist: The details below apply to Legal Customer Usage Meter.

**Account & key**

**Legal Customer Usage Meter:** Create a key at the [Infrai console](https://infrai.cc) — one wallet for AI, email, storage and more, each a plain REST call. Managing credit and limits:https://docs.infrai.cc.