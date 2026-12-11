
from datetime import datetime, timezone

from sqlalchemy import select

from hr_assistant.database.connection import SessionLocal
from hr_assistant.models.employee import Employee
from hr_assistant.models.meeting import Meeting


VALID_MEETING_STATUSES = {
    "Scheduled",
    "Completed",
    "Cancelled",
}


def _meeting_to_dict(meeting: Meeting) -> dict:
    return {
        "id": meeting.id,
        "employee_id": meeting.employee.employee_id,
        "employee_name": (
            f"{meeting.employee.first_name} "
            f"{meeting.employee.last_name}"
        ),
        "title": meeting.title,
        "description": meeting.description,
        "meeting_date": meeting.meeting_date,
        "status": meeting.status,
        "created_at": meeting.created_at,
    }


def schedule_meeting(
    employee_id: str,
    title: str,
    meeting_date: datetime,
    description: str | None = None,
) -> dict:

    if meeting_date.tzinfo is None:
        raise ValueError(
            "Meeting date must include a timezone."
        )

    if meeting_date <= datetime.now(timezone.utc):
        raise ValueError(
            "Meeting date must be in the future."
        )

    with SessionLocal() as session:
        employee = session.scalar(
            select(Employee).where(
                Employee.employee_id == employee_id
            )
        )

        if employee is None:
            raise ValueError("Employee not found.")

        meeting = Meeting(
            employee_id=employee.id,
            title=title,
            description=description,
            meeting_date=meeting_date,
        )

        session.add(meeting)
        session.flush()

        result = _meeting_to_dict(meeting)

        session.commit()
        return result


def get_meeting_by_id(meeting_id: int) -> dict | None:

    with SessionLocal() as session:
        meeting = session.get(Meeting, meeting_id)

        if meeting is None:
            return None

        return _meeting_to_dict(meeting)


def get_meetings_by_employee(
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

        meetings = session.scalars(
            select(Meeting)
            .where(Meeting.employee_id == employee.id)
            .order_by(Meeting.meeting_date)
        ).all()

        return [_meeting_to_dict(meeting) for meeting in meetings]


def update_meeting_status(
    meeting_id: int,
    status: str,
) -> dict:

    if status not in VALID_MEETING_STATUSES:
        raise ValueError("Invalid meeting status.")

    with SessionLocal() as session:
        meeting = session.get(Meeting, meeting_id)

        if meeting is None:
            raise ValueError("Meeting not found.")

        meeting.status = status

        session.flush()
        result = _meeting_to_dict(meeting)

        session.commit()
        return result


def cancel_meeting(meeting_id: int) -> dict:
    return update_meeting_status(
        meeting_id,
        "Cancelled",
    )


def get_all_meetings() -> list[dict]:

    with SessionLocal() as session:
        meetings = session.scalars(
            select(Meeting).order_by(Meeting.meeting_date)
        ).all()

        return [_meeting_to_dict(meeting) for meeting in meetings]
