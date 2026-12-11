
from sqlalchemy import select
from sqlalchemy.exc import IntegrityError

from hr_assistant.database.connection import SessionLocal
from hr_assistant.models.employee import Employee
from hr_assistant.models.it_ticket import ITTicket


VALID_TICKET_STATUSES = {
    "Open",
    "In Progress",
    "Closed",
    "Rejected",
}


def _ticket_to_dict(ticket: ITTicket) -> dict:
    return {
        "id": ticket.id,
        "employee_id": ticket.employee.employee_id,
        "employee_name": (
            f"{ticket.employee.first_name} "
            f"{ticket.employee.last_name}"
        ),
        "title": ticket.title,
        "description": ticket.description,
        "status": ticket.status,
        "created_at": ticket.created_at,
        "updated_at": ticket.updated_at,
    }


def create_ticket(
    employee_id: str,
    title: str,
    description: str,
) -> dict:

    with SessionLocal() as session:
        employee = session.scalar(
            select(Employee).where(
                Employee.employee_id == employee_id
            )
        )

        if employee is None:
            raise ValueError("Employee not found.")

        ticket = ITTicket(
            employee_id=employee.id,
            title=title,
            description=description,
        )

        try:
            session.add(ticket)
            session.flush()

            result = _ticket_to_dict(ticket)

            session.commit()
            return result

        except IntegrityError:
            session.rollback()
            raise ValueError("Unable to create IT ticket.")


def get_ticket_by_id(ticket_id: int) -> dict | None:

    with SessionLocal() as session:
        ticket = session.get(ITTicket, ticket_id)

        if ticket is None:
            return None

        return _ticket_to_dict(ticket)


def update_ticket_status(
    ticket_id: int,
    status: str,
) -> dict:

    if status not in VALID_TICKET_STATUSES:
        raise ValueError("Invalid ticket status.")

    with SessionLocal() as session:
        ticket = session.get(ITTicket, ticket_id)

        if ticket is None:
            raise ValueError("Ticket not found.")

        ticket.status = status

        session.flush()
        result = _ticket_to_dict(ticket)

        session.commit()
        return result


def get_tickets_by_employee(
    employee_id: str,
) -> list[dict]:

    with SessionLocal() as session:
        employee = session.scalar(
            select(Employee).where(
                Employee.employee_id == employee_id
            )
        )

        if employee is None:
            raise ValueError("Employee not found.")

        tickets = session.scalars(
            select(ITTicket).where(
                ITTicket.employee_id == employee.id
            )
        ).all()

        return [_ticket_to_dict(ticket) for ticket in tickets]


def get_tickets_by_status(
    status: str,
) -> list[dict]:

    if status not in VALID_TICKET_STATUSES:
        raise ValueError("Invalid ticket status.")

    with SessionLocal() as session:
        tickets = session.scalars(
            select(ITTicket).where(
                ITTicket.status == status
            )
        ).all()

        return [_ticket_to_dict(ticket) for ticket in tickets]


def get_all_tickets() -> list[dict]:

    with SessionLocal() as session:
        tickets = session.scalars(
            select(ITTicket)
        ).all()

        return [_ticket_to_dict(ticket) for ticket in tickets]
