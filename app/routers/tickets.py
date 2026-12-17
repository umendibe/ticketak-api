"""Bideratzaileak (routers): ticket baten esleipenaren endpoint berria."""

from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, Path, status
from sqlalchemy.orm import Session

from .. import models, schemas, services
from ..db import get_db

router = APIRouter(prefix="/tickets", tags=["tickets"])

DbSession = Annotated[Session, Depends(get_db)]


# ---------------------------------------------------------------------------
# Endpoint berria (api-endpoint skill-a): POST /tickets/{ticket_id}/assign
# Deskribapena: ticket bat erabiltzaile bati esleitzen dio. `assignee: null` edo
# testu hutsa bidaliz gero, lehendik zegoen esleipena kentzen du.
# Erantzun-eskema: schemas.TicketRead (ticket osoa, eguneratuta).
# Egoera-kodeak: 200 OK arrakastatsua; 404 ticket-a ez bada existitzen;
# 422 gorputza edo `ticket_id` baliogabea bada (Pydantic/FastAPI balidazioa).
# ---------------------------------------------------------------------------
@router.post(
    "/{ticket_id}/assign",
    response_model=schemas.TicketRead,
    status_code=status.HTTP_200_OK,
    summary="Esleitu ticket bat erabiltzaile bati",
    description=(
        "Ticket baten `assignee` eremua ezartzen du. "
        "`assignee` null edo zuriuneak baino ez bada, esleipena kentzen da."
    ),
    responses={404: {"description": "Ticket ez da aurkitu"}},
)
def assign_ticket(
    ticket_id: Annotated[
        int,
        Path(ge=1, description="Ticket-aren identifikatzailea (>= 1)"),
    ],
    payload: schemas.TicketAssign,
    db: DbSession,
) -> models.Ticket:
    ticket = services.get_ticket(db, ticket_id)
    if ticket is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Ticket ez da aurkitu",
        )

    return services.assign_ticket(db, ticket, payload.assignee)
