from datetime import datetime
from enum import StrEnum
from threading import Lock

from pydantic import BaseModel, Field


class LegalEventKind(StrEnum):
    MATTER_INTAKE = "matter_intake"
    SIGNED_DOCUMENT_DELIVERY = "signed_document_delivery"
    DEADLINE_FOLLOW_UP = "deadline_follow_up"


EVENT_UNITS: dict[LegalEventKind, int] = {
    LegalEventKind.MATTER_INTAKE: 3,
    LegalEventKind.SIGNED_DOCUMENT_DELIVERY: 2,
    LegalEventKind.DEADLINE_FOLLOW_UP: 1,
}


class MatterUsageEvent(BaseModel):
    event_id: str = Field(min_length=1)
    customer_id: str = Field(min_length=1)
    matter_id: str = Field(min_length=1)
    kind: LegalEventKind
    occurred_at: datetime


class MeteringResult(BaseModel):
    accepted: bool
    billable_units: int


class CustomerUsage(BaseModel):
    customer_id: str
    billable_units: int
    event_count: int


class UsageLedger:
    """Thread-safe in-memory boundary; event IDs are the deduplication key."""

    def __init__(self) -> None:
        self._seen: set[str] = set()
        self._units: dict[str, int] = {}
        self._counts: dict[str, int] = {}
        self._lock = Lock()

    def record(self, event: MatterUsageEvent) -> MeteringResult:
        units = EVENT_UNITS[event.kind]
        with self._lock:
            if event.event_id in self._seen:
                return MeteringResult(accepted=False, billable_units=units)
            self._seen.add(event.event_id)
            self._units[event.customer_id] = self._units.get(event.customer_id, 0) + units
            self._counts[event.customer_id] = self._counts.get(event.customer_id, 0) + 1
        return MeteringResult(accepted=True, billable_units=units)

    def customer_usage(self, customer_id: str) -> CustomerUsage:
        return CustomerUsage(
            customer_id=customer_id,
            billable_units=self._units.get(customer_id, 0),
            event_count=self._counts.get(customer_id, 0),
        )

