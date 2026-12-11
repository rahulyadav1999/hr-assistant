
from datetime import date, datetime
from typing import Any

from langgraph.graph import StateGraph, START, END

from hr_assistant.workflows.onboarding_state import OnboardingState

from hr_assistant.services.employee_service import create_employee
from hr_assistant.services.ticket_service import create_ticket
from hr_assistant.services.meeting_service import schedule_meeting
from hr_assistant.integrations.email_service import create_welcome_email


def _json_safe(value: Any) -> Any:
    """Convert dates and nested objects into JSON-safe values."""
    if isinstance(value, (date, datetime)):
        return value.isoformat()

    if isinstance(value, dict):
        return {
            key: _json_safe(item)
            for key, item in value.items()
        }

    if isinstance(value, list):
        return [_json_safe(item) for item in value]

    return value


def create_employee_node(state: OnboardingState) -> dict:
    """Create the employee record."""

    try:
        employee = create_employee(
            employee_id=state["employee_id"],
            first_name=state["first_name"],
            last_name=state["last_name"],
            email=state["email"],
            employment_type=state["employment_type"],
            designation=state["designation"],
            department_id=state["department_id"],
            joining_date=state["joining_date"],
            reporting_manager_id=state.get("reporting_manager_id"),
        )

        employee_result = {
            "employee_id": employee.employee_id,
            "name": f"{employee.first_name} {employee.last_name}",
            "email": employee.email,
            "designation": employee.designation,
            "department_id": employee.department_id,
            "status": employee.status,
        }

        return {
            "employee_result": employee_result,
            "completed_tasks": state.get("completed_tasks", [])
            + ["Employee record created"],
        }

    except Exception as error:
        return {
            "errors": state.get("errors", [])
            + [f"Employee creation failed: {error}"]
        }


def create_it_tickets_node(state: OnboardingState) -> dict:
    """Create the three standard IT onboarding tickets."""

    if not state.get("employee_result"):
        return {
            "pending_tasks": state.get("pending_tasks", [])
            + ["IT ticket creation"]
        }

    tickets = [
        {
            "title": "Laptop Provisioning",
            "description": "Prepare and assign a laptop for the new employee.",
        },
        {
            "title": "Email Account Setup",
            "description": "Create and configure the employee's official email account.",
        },
        {
            "title": "Software Access",
            "description": "Provide access to required software and development tools.",
        },
    ]

    ticket_results = []
    errors = []

    for ticket in tickets:
        try:
            result = create_ticket(
                employee_id=state["employee_id"],
                title=ticket["title"],
                description=ticket["description"],
            )
            ticket_results.append(_json_safe(result))

        except Exception as error:
            errors.append(
                f"{ticket['title']} failed: {error}"
            )

    completed_tasks = state.get("completed_tasks", [])

    if ticket_results:
        completed_tasks.append(
            f"{len(ticket_results)} IT ticket(s) created"
        )

    return {
        "ticket_results": ticket_results,
        "completed_tasks": completed_tasks,
        "errors": state.get("errors", []) + errors,
    }


def prepare_welcome_email_node(state: OnboardingState) -> dict:
    """Prepare a welcome email without sending it."""

    if not state.get("employee_result"):
        return {
            "pending_tasks": state.get("pending_tasks", [])
            + ["Welcome email preparation"]
        }

    try:
        employee_name = (
            f"{state['first_name']} {state['last_name']}"
        )

        email_draft = create_welcome_email(
            employee_name=employee_name,
            recipient_email=state["email"],
            designation=state["designation"],
            joining_date=state["joining_date"],
        )

        return {
            "email_draft": email_draft,
            "completed_tasks": state.get("completed_tasks", [])
            + ["Welcome email draft prepared"],
            "pending_tasks": state.get("pending_tasks", [])
            + ["HR approval and email sending"],
        }

    except Exception as error:
        return {
            "errors": state.get("errors", [])
            + [f"Welcome email preparation failed: {error}"]
        }


def schedule_orientation_node(state: OnboardingState) -> dict:
    """Schedule the new employee's orientation meeting."""

    if not state.get("employee_result"):
        return {
            "pending_tasks": state.get("pending_tasks", [])
            + ["Orientation meeting scheduling"]
        }

    meeting_date = state.get("meeting_date")

    if meeting_date is None:
        return {
            "pending_tasks": state.get("pending_tasks", [])
            + ["Orientation meeting scheduling: meeting date not provided"]
        }

    try:
        meeting_result = schedule_meeting(
            employee_id=state["employee_id"],
            title="New Employee Orientation",
            meeting_date=meeting_date,
            description=(
                "Introduction to the organization, HR policies, "
                "team, and onboarding process."
            ),
        )

        return {
            "meeting_result": _json_safe(meeting_result),
            "completed_tasks": state.get("completed_tasks", [])
            + ["Orientation meeting scheduled"],
        }

    except Exception as error:
        return {
            "errors": state.get("errors", [])
            + [f"Orientation scheduling failed: {error}"]
        }


def summarize_onboarding_node(state: OnboardingState) -> dict:
    """Prepare the final onboarding status."""

    completed = state.get("completed_tasks", [])
    pending = state.get("pending_tasks", [])
    errors = state.get("errors", [])

    if errors:
        overall_status = "Completed with errors"
    elif pending:
        overall_status = "Awaiting pending actions"
    else:
        overall_status = "Completed"

    return {
        "completed_tasks": completed,
        "pending_tasks": pending,
        "errors": errors,
        "overall_status": overall_status,
    }


def build_onboarding_graph():
    """Build and compile the LangGraph onboarding workflow."""

    workflow = StateGraph(OnboardingState)

    workflow.add_node("create_employee", create_employee_node)
    workflow.add_node("create_it_tickets", create_it_tickets_node)
    workflow.add_node("prepare_welcome_email", prepare_welcome_email_node)
    workflow.add_node("schedule_orientation", schedule_orientation_node)
    workflow.add_node("summarize_onboarding", summarize_onboarding_node)

    workflow.add_edge(START, "create_employee")
    workflow.add_edge("create_employee", "create_it_tickets")
    workflow.add_edge("create_it_tickets", "prepare_welcome_email")
    workflow.add_edge("prepare_welcome_email", "schedule_orientation")
    workflow.add_edge("schedule_orientation", "summarize_onboarding")
    workflow.add_edge("summarize_onboarding", END)

    return workflow.compile()


onboarding_graph = build_onboarding_graph()


def run_onboarding(
    employee_id: str,
    first_name: str,
    last_name: str,
    email: str,
    employment_type: str,
    designation: str,
    department_id: int,
    joining_date: str,
    meeting_date: str | None = None,
    reporting_manager_id: int | None = None,
) -> dict:
    """Run the complete employee onboarding workflow."""

    parsed_joining_date = date.fromisoformat(joining_date)

    parsed_meeting_date = (
        datetime.fromisoformat(meeting_date)
        if meeting_date
        else None
    )

    initial_state = {
        "employee_id": employee_id,
        "first_name": first_name,
        "last_name": last_name,
        "email": email,
        "employment_type": employment_type,
        "designation": designation,
        "department_id": department_id,
        "joining_date": parsed_joining_date,
        "reporting_manager_id": reporting_manager_id,
        "meeting_date": parsed_meeting_date,
        "completed_tasks": [],
        "pending_tasks": [],
        "errors": [],
    }

    result = onboarding_graph.invoke(initial_state)

    return _json_safe(result)
