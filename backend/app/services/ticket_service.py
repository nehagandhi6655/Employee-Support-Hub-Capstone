from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models.ticket import Ticket
from app.models.ticket_history import TicketHistory
from app.models.user import User
from app.schemas.ticket import TicketCreate, TicketUpdate


def create_ticket(
    db: Session,
    ticket_data: TicketCreate,
    current_user: User,
) -> Ticket:
    ticket = Ticket(
        title=ticket_data.title,
        description=ticket_data.description,
        category=ticket_data.category,
        priority=ticket_data.priority,
        created_by=current_user.id,
    )

    db.add(ticket)
    db.commit()
    db.refresh(ticket)

    history = TicketHistory(
        ticket_id=ticket.id,
        changed_by=current_user.id,
        action="Ticket created",
    )

    db.add(history)
    db.commit()

    return ticket


def get_user_tickets(db: Session, user_id: int) -> list[Ticket]:
    statement = (
        select(Ticket)
        .where(Ticket.created_by == user_id)
        .order_by(Ticket.created_at.desc())
    )
    return list(db.scalars(statement).all())


def get_all_tickets(db: Session) -> list[Ticket]:
    statement = select(Ticket).order_by(Ticket.created_at.desc())
    return list(db.scalars(statement).all())


def get_ticket_by_id(db: Session, ticket_id: int) -> Ticket | None:
    return db.get(Ticket, ticket_id)


def update_ticket(
    db: Session,
    ticket: Ticket,
    update_data: TicketUpdate,
    current_user: User,
) -> Ticket:
    changes = update_data.model_dump(exclude_unset=True)

    for field, new_value in changes.items():
        old_value = getattr(ticket, field)

        if old_value != new_value:
            setattr(ticket, field, new_value)

            history = TicketHistory(
                ticket_id=ticket.id,
                changed_by=current_user.id,
                action=f"{field} updated",
                old_value=str(old_value) if old_value is not None else None,
                new_value=str(new_value) if new_value is not None else None,
            )
            db.add(history)

    db.commit()
    db.refresh(ticket)

    return ticket