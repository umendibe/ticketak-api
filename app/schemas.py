"""Pydantic eskemak: sarrera eta irteerako datuak balidatzeko."""

from datetime import datetime

from pydantic import BaseModel, ConfigDict, Field, field_validator

from .models import TicketPriority, TicketStatus

MAX_TAGS = 5
MAX_TAG_LENGTH = 30


def normalize_tags(value):
    """Etiketak normalizatu: minuskulak, espazioak kenduta eta bikoiztuak ezabatuta."""

    if value is None or not isinstance(value, list):
        return value

    normalized: list[str] = []
    for raw in value:
        if not isinstance(raw, str):
            return value
        tag = raw.strip().lower()
        if not tag or len(tag) > MAX_TAG_LENGTH:
            raise ValueError(
                f"Etiketa bakoitzak 1–{MAX_TAG_LENGTH} karaktere izan behar ditu"
            )
        if tag not in normalized:
            normalized.append(tag)

    if len(normalized) > MAX_TAGS:
        raise ValueError(f"Gehienez {MAX_TAGS} etiketa onartzen dira")
    return normalized


class TicketBase(BaseModel):
    title: str = Field(min_length=3, max_length=120)
    description: str = Field(default="", max_length=2000)
    status: TicketStatus = TicketStatus.open
    priority: TicketPriority = TicketPriority.medium
    assignee: str | None = Field(default=None, max_length=80)
    tags: list[str] = Field(default_factory=list)

    @field_validator("tags", mode="before")
    @classmethod
    def normalize_tag_list(cls, value):
        return normalize_tags(value)

    @field_validator("title", "description", mode="before")
    @classmethod
    def strip_text(cls, value):
        if isinstance(value, str):
            return value.strip()
        return value

    @field_validator("assignee", mode="before")
    @classmethod
    def blank_assignee_to_none(cls, value):
        if isinstance(value, str):
            value = value.strip()
            return value or None
        return value


class TicketCreate(TicketBase):
    pass


class TicketUpdate(BaseModel):
    title: str | None = Field(default=None, max_length=120)
    description: str | None = Field(default=None, max_length=2000)
    status: TicketStatus | None = None
    priority: TicketPriority | None = None
    assignee: str | None = Field(default=None, max_length=80)
    tags: list[str] | None = None

    @field_validator("tags", mode="before")
    @classmethod
    def normalize_tag_list(cls, value):
        return normalize_tags(value)

    @field_validator("title", "description", mode="before")
    @classmethod
    def strip_text(cls, value):
        if isinstance(value, str):
            return value.strip()
        return value

    @field_validator("assignee", mode="before")
    @classmethod
    def blank_assignee_to_none(cls, value):
        if isinstance(value, str):
            value = value.strip()
            return value or None
        return value


class TicketRead(TicketBase):
    id: int
    created_at: datetime
    updated_at: datetime

    model_config = ConfigDict(from_attributes=True)


# ---------------------------------------------------------------------------
# Endpoint berria: GET /tickets/stats
# Erantzun-eskema: ticketen laburpen-estatistikak (ez du modelorik zuzenean).
# ---------------------------------------------------------------------------
class TicketStats(BaseModel):
    """Ticketen laburpen-estatistikak: guztira eta egoera/lehentasun bidezko kopuruak."""

    total: int = Field(ge=0)
    by_status: dict[TicketStatus, int]
    by_priority: dict[TicketPriority, int]


# ---------------------------------------------------------------------------
# Endpoint berria: POST /tickets/{ticket_id}/assign (api-endpoint skill-a)
# Eskaera-eskema: ticket bat erabiltzaile bati esleitzeko gorputza.
# `assignee: null` edo testu hutsa bidaltzeak esleipena kentzen du.
# ---------------------------------------------------------------------------
class TicketAssign(BaseModel):
    """Esleipen-eskaeraren gorputza: `assignee` derrigorrezkoa da (null baimenduta)."""

    assignee: str | None = Field(
        ...,
        max_length=80,
        examples=["ane"],
        description="Ticket-a esleituko zaion erabiltzailea; null bada, esleipena kentzen da.",
    )

    @field_validator("assignee", mode="before")
    @classmethod
    def blank_assignee_to_none(cls, value):
        if isinstance(value, str):
            value = value.strip()
            return value or None
        return value
