from datetime import datetime, timezone

from legal_usage.matter_meter import LegalEventKind, MatterUsageEvent, UsageLedger


def test_delivery_retry_is_counted_once() -> None:
    ledger = UsageLedger()
    event = MatterUsageEvent(
        event_id="evt-delivery-1007",
        customer_id="firm-42",
        matter_id="matter-884",
        kind=LegalEventKind.SIGNED_DOCUMENT_DELIVERY,
        occurred_at=datetime(2026, 9, 17, 9, 30, tzinfo=timezone.utc),
    )

    first = ledger.record(event)
    retry = ledger.record(event)
    usage = ledger.customer_usage("firm-42")

    assert first.accepted is True
    assert retry.accepted is False
    assert usage.billable_units == 2
    assert usage.event_count == 1

