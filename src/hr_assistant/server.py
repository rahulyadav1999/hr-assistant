
from datetime import date, datetime

from mcp.server import MCPServer


from hr_assistant.services.employee_service import (
    create_employee,
    get_employee_by_id,
    get_all_employees,
    delete_employee,
)

from hr_assistant.services.department_service import (
    get_all_departments,
    get_employee_count_by_department,
)

from hr_assistant.services.ticket_service import (
    create_ticket,
    get_ticket_by_id,
    get_all_tickets,
    get_tickets_by_employee,
    update_ticket_status,
)

from hr_assistant.services.meeting_service import (
    schedule_meeting,
    get_meetings_by_employee,
    get_all_meetings,
    update_meeting_status,
)

from hr_assistant.integrations.email_service import (
    create_welcome_email,
    send_email,
)

from hr_assistant.workflows.onboarding_graph import run_onboarding

mcp = MCPServer("HR Assistant")


def serialize(value):
    """Convert service results into JSON-friendly data."""

    if value is None:
        return None

    if isinstance(value, (date, datetime)):
        return value.isoformat()

    if isinstance(value, dict):
        return {
            key: serialize(item)
            for key, item in value.items()
        }

    if isinstance(value, (list, tuple)):
        return [serialize(item) for item in value]

    if hasattr(value, "__table__"):
        return {
            column.name: serialize(
                getattr(value, column.name)
            )
            for column in value.__table__.columns
        }

    if isinstance(value, (str, int, float, bool)):
        return value

    return str(value)


def execute_service(function, *args, **kwargs):
    """Return service results or clear error messages."""

    try:
        result = function(*args, **kwargs)
        return serialize(result)
    except (ValueError, TypeError) as error:
        return {"error": str(error)}
    except Exception:
        return {
            "error": "An unexpected error occurred while processing the request."
        }


# --------------------------------------------------
# EMPLOYEE MANAGEMENT TOOLS
# --------------------------------------------------

@mcp.tool()
def create_new_employee(
    employee_id: str,
    first_name: str,
    last_name: str,
    email: str,
    employment_type: str,
    designation: str,
    department_id: int,
    joining_date: str,
    reporting_manager_id: int | None = None,
) -> dict:
    """Create a new employee record in the HR database."""

    try:
        parsed_date = date.fromisoformat(joining_date)
    except ValueError:
        return {"error": "Joining date must use YYYY-MM-DD format."}

    return execute_service(
        create_employee,
        employee_id=employee_id,
        first_name=first_name,
        last_name=last_name,
        email=email,
        employment_type=employment_type,
        designation=designation,
        department_id=department_id,
        joining_date=parsed_date,
        reporting_manager_id=reporting_manager_id,
    )


@mcp.tool()
def get_employee(employee_id: str) -> dict:
    """Retrieve an employee using their employee ID."""

    return execute_service(get_employee_by_id, employee_id)


@mcp.tool()
def list_employees() -> list:
    """List all employees in the HR database."""

    return execute_service(get_all_employees)


@mcp.tool()
def deactivate_employee(employee_id: str):
    """Deactivate an employee without permanently deleting the record."""

    return execute_service(delete_employee, employee_id)


# --------------------------------------------------
# DEPARTMENT TOOLS
# --------------------------------------------------

@mcp.tool()
def list_departments() -> list:
    """List all departments in the organization."""

    return execute_service(get_all_departments)


@mcp.tool()
def department_employee_count(department_id: int):
    """Get the number of employees in a department."""

    return execute_service(
        get_employee_count_by_department,
        department_id,
    )


# --------------------------------------------------
# IT TICKET TOOLS
# --------------------------------------------------

@mcp.tool()
def create_it_ticket(
    employee_id: str,
    title: str,
    description: str,
) -> dict:
    """Create an IT support ticket for an employee."""

    return execute_service(
        create_ticket,
        employee_id,
        title,
        description,
    )


@mcp.tool()
def get_it_ticket(ticket_id: int):
    """Retrieve an IT ticket by its ID."""

    return execute_service(get_ticket_by_id, ticket_id)


@mcp.tool()
def list_it_tickets():
    """List all IT support tickets."""

    return execute_service(get_all_tickets)


@mcp.tool()
def employee_it_tickets(employee_id: str):
    """List all IT tickets belonging to an employee."""

    return execute_service(
        get_tickets_by_employee,
        employee_id,
    )


@mcp.tool()
def change_it_ticket_status(
    ticket_id: int,
    status: str,
):
    """Update an IT ticket status."""

    return execute_service(
        update_ticket_status,
        ticket_id,
        status,
    )


# --------------------------------------------------
# MEETING TOOLS
# --------------------------------------------------

@mcp.tool()
def schedule_employee_meeting(
    employee_id: str,
    title: str,
    meeting_date: str,
    description: str = "",
):
    """Schedule a meeting for an employee.

    meeting_date must be ISO 8601 and include a timezone,
    for example 2027-01-15T10:00:00+05:30.
    """

    try:
        parsed_date = datetime.fromisoformat(meeting_date)
    except ValueError:
        return {
            "error": "Use an ISO 8601 meeting date with a timezone."
        }

    return execute_service(
        schedule_meeting,
        employee_id,
        title,
        parsed_date,
        description or None,
    )


@mcp.tool()
def employee_meetings(employee_id: str):
    """List scheduled meetings for an employee."""

    return execute_service(
        get_meetings_by_employee,
        employee_id,
    )


@mcp.tool()
def list_all_meetings():
    """List all meetings in the HR system."""

    return execute_service(get_all_meetings)


@mcp.tool()
def change_meeting_status(
    meeting_id: int,
    status: str,
):
    """Update a meeting status to Scheduled, Completed, or Cancelled."""

    return execute_service(
        update_meeting_status,
        meeting_id,
        status,
    )


# --------------------------------------------------
# EMAIL TOOLS
# --------------------------------------------------

@mcp.tool()
def prepare_welcome_email(
    employee_id: str,
    hr_contact_name: str = "HR Team",
):
    """Prepare a welcome email draft for an existing employee."""

    employee = get_employee_by_id(employee_id)

    if employee is None:
        return {"error": "Employee not found."}

    if isinstance(employee, dict):
        first_name = employee["first_name"]
        last_name = employee["last_name"]
        email = employee["email"]
        designation = employee["designation"]
        joining_date = employee["joining_date"]
    else:
        first_name = employee.first_name
        last_name = employee.last_name
        email = employee.email
        designation = employee.designation
        joining_date = employee.joining_date

    if isinstance(joining_date, str):
        joining_date = date.fromisoformat(joining_date)

    return execute_service(
        create_welcome_email,
        f"{first_name} {last_name}",
        email,
        designation,
        joining_date,
        hr_contact_name,
    )


@mcp.tool()
def send_approved_email(
    recipient: str,
    subject: str,
    body: str,
    approval_phrase: str,
):
    """Send an email only when the user explicitly provides APPROVE SEND."""

    if approval_phrase != "APPROVE SEND":
        return {
            "error": "Email not sent. Explicit approval is required."
        }

    draft = {
        "to": recipient,
        "subject": subject,
        "body": body,
    }

    return execute_service(
        send_email,
        draft,
        approved=True,
    )


# --------------------------------------------------
# LANGGRAPH ONBOARDING WORKFLOW
# --------------------------------------------------

@mcp.tool()
def start_employee_onboarding(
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
    """
    Start the complete employee onboarding workflow using LangGraph.

    joining_date format: YYYY-MM-DD.

    meeting_date format: ISO 8601 with timezone,
    for example 2026-12-14T10:00:00+05:30.
    """

    try:
        result = run_onboarding(
            employee_id=employee_id,
            first_name=first_name,
            last_name=last_name,
            email=email,
            employment_type=employment_type,
            designation=designation,
            department_id=department_id,
            joining_date=joining_date,
            meeting_date=meeting_date,
            reporting_manager_id=reporting_manager_id,
        )

        return serialize(result)

    except (ValueError, TypeError) as error:
        return {"error": str(error)}

    except Exception:
        return {
            "error": "Unexpected error occurred during employee onboarding."
        }


# --------------------------------------------------
# MCP RESOURCE
# --------------------------------------------------

@mcp.resource("hr://onboarding-checklist")
def onboarding_checklist() -> str:
    """Provide the standard employee onboarding checklist."""

    return """
    EMPLOYEE ONBOARDING CHECKLIST

    1. Create the employee record.
    2. Confirm department and reporting manager.
    3. Create an IT laptop provisioning ticket.
    4. Create an employee email account request.
    5. Create required software access tickets.
    6. Prepare the welcome email.
    7. Obtain approval before sending the email.
    8. Schedule the employee orientation meeting.
    9. Review outstanding onboarding tasks.
    """


# --------------------------------------------------
# MCP PROMPT
# --------------------------------------------------

@mcp.prompt()
def intern_onboarding_prompt(
    employee_name: str,
    designation: str,
) -> str:
    """Generate instructions for an intern onboarding workflow."""

    return f"""
    You are an HR onboarding assistant.

    Help HR onboard the following employee:

    Employee name: {employee_name}
    Designation: {designation}

    Follow these steps:

    1. Check the available departments.
    2. Create the employee record only after
       collecting the required information.
    3. Create the necessary IT support tickets.
    4. Prepare a welcome email for HR review.
    5. Never send an email without explicit approval.
    6. Schedule an orientation meeting when
       the date and time have been confirmed.
    7. Summarize completed and pending tasks.

    Do not invent employee information or claim
    that an action succeeded unless the tool confirms it.
    """


if __name__ == "__main__":
    mcp.run()
