"""Negozio-logika: ticketen CRUD-a eta egoera-aldaketen arauak."""

from sqlalchemy import func, select, text
from sqlalchemy.orm import Session

from . import models, schemas

ALLOWED_TRANSITIONS: dict[models.TicketStatus, set[models.TicketStatus]] = {
    models.TicketStatus.open: {models.TicketStatus.in_progress},
    models.TicketStatus.in_progress: {
        models.TicketStatus.blocked,
        models.TicketStatus.closed,
    },
    models.TicketStatus.blocked: {models.TicketStatus.in_progress},
    models.TicketStatus.closed: {models.TicketStatus.open},
}


def validate_status_transition(
    current: models.TicketStatus, new: models.TicketStatus
) -> None:
    """Egoera-aldaketa baimenduta dagoen egiaztatu.

    Egoera bera ezartzea ez da errorea (PATCH idempotentea delako).
    """

    if current == new:
        return
    allowed = ALLOWED_TRANSITIONS.get(current, set())
    if new not in allowed:
        raise ValueError(
            f"Egoera-aldaketa ez da baimenduta: {current.value} -> {new.value}"
        )


def create_ticket(db: Session, data: schemas.TicketCreate) -> models.Ticket:
    ticket = models.Ticket(**data.model_dump())
    db.add(ticket)
    db.commit()
    db.refresh(ticket)
    return ticket


def list_tickets(
    db: Session,
    status: models.TicketStatus | None = None,
    priority: models.TicketPriority | None = None,
    tag: str | None = None,
) -> list[models.Ticket]:
    stmt = select(models.Ticket).order_by(models.Ticket.id)
    if status is not None:
        stmt = stmt.where(models.Ticket.status == status)
    if priority is not None:
        stmt = stmt.where(models.Ticket.priority == priority)
    tickets = list(db.scalars(stmt).all())
    if tag:
        tickets = [ticket for ticket in tickets if tag in ticket.tags]
    return tickets


def search_tickets(db: Session, term: str) -> list[models.Ticket]:
    sql = text("SELECT id FROM tickets WHERE title LIKE :pattern ORDER BY id")
    ids = [row[0] for row in db.execute(sql, {"pattern": f"%{term}%"})]
    return [db.get(models.Ticket, ticket_id) for ticket_id in ids]


def get_ticket(db: Session, ticket_id: int) -> models.Ticket | None:
    return db.get(models.Ticket, ticket_id)


def update_ticket(
    db: Session, ticket: models.Ticket, data: schemas.TicketUpdate
) -> models.Ticket:
    updates = data.model_dump(exclude_unset=True)

    for field in ("title", "description", "status", "priority", "tags"):
        if field in updates and updates[field] is None:
            raise ValueError(f"{field} eremua ezin da null izan")

    new_status = updates.get("status")
    if new_status is not None:
        validate_status_transition(ticket.status, new_status)

    for field, value in updates.items():
        setattr(ticket, field, value)

    db.commit()
    db.refresh(ticket)
    return ticket


def delete_ticket(db: Session, ticket: models.Ticket) -> None:
    try:
        db.delete(ticket)
        db.commit()
    except:
        db.rollback()


# ---------------------------------------------------------------------------
# Endpoint berria: GET /tickets/stats
# Zerbitzu-funtzioa: ticketak egoera eta lehentasunaren arabera zenbatu.
# Egoera/lehentasun bakoitza beti agertzen da, baita kopurua 0 denean ere.
# ---------------------------------------------------------------------------
def ticket_stats(db: Session) -> schemas.TicketStats:
    """Itzuli ticketen laburpen-estatistikak: guztira, egoeraka eta lehentasunaka."""

    by_status = {status: 0 for status in models.TicketStatus}
    by_priority = {priority: 0 for priority in models.TicketPriority}

    status_rows = db.execute(
        select(models.Ticket.status, func.count(models.Ticket.id)).group_by(
            models.Ticket.status
        )
    )
    for status, count in status_rows:
        by_status[status] = count

    priority_rows = db.execute(
        select(models.Ticket.priority, func.count(models.Ticket.id)).group_by(
            models.Ticket.priority
        )
    )
    for priority, count in priority_rows:
        by_priority[priority] = count

    total = db.scalar(select(func.count()).select_from(models.Ticket)) or 0

    return schemas.TicketStats(
        total=total,
        by_status=by_status,
        by_priority=by_priority,
    )


# ---------------------------------------------------------------------------
# Endpoint berria: POST /tickets/{ticket_id}/assign (api-endpoint skill-a)
# Zerbitzu-funtzioa: ticket baten esleipena ezarri edo kendu eta gorde.
# ---------------------------------------------------------------------------
def assign_ticket(
    db: Session, ticket: models.Ticket, assignee: str | None
) -> models.Ticket:
    """Esleitu ticket-a `assignee` erabiltzaileari; `None` bada, esleipena kendu."""

    ticket.assignee = assignee
    db.commit()
    db.refresh(ticket)
    return ticket
