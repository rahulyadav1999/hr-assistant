
from datetime import date, datetime
from typing import Any, NotRequired, TypedDict


class OnboardingState(TypedDict):
    # Employee information
    employee_id: str
    first_name: str
    last_name: str
    email: str
    employment_type: str
    designation: str
    department_id: int
    joining_date: date
    reporting_manager_id: NotRequired[int | None]

    # Orientation meeting information
    meeting_date: NotRequired[datetime]

    # Workflow results
    employee_result: NotRequired[dict[str, Any]]
    ticket_results: NotRequired[list[dict[str, Any]]]
    email_draft: NotRequired[dict[str, Any]]
    meeting_result: NotRequired[dict[str, Any]]

    # Approval and execution tracking
    email_approved: NotRequired[bool]
    completed_tasks: NotRequired[list[str]]
    pending_tasks: NotRequired[list[str]]
    errors: NotRequired[list[str]]
    overall_status: NotRequired[str]
