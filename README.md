# HR Assistant – Agentic HR Automation using MCP and LangGraph

An AI-powered HR automation assistant that streamlines employee onboarding and HR operations using **Model Context Protocol (MCP), LangGraph, Python, and SQLAlchemy**.

The system connects a conversational AI interface with an HR management backend, allowing users to manage employee records, generate IT provisioning requests, schedule orientation meetings, and prepare welcome emails through natural-language instructions.

## Project Overview

Traditional employee onboarding involves several repetitive tasks, including creating employee records, requesting IT resources, scheduling orientation meetings, and communicating with new employees.

This project demonstrates how an agentic AI system can coordinate these operations through a unified conversational interface.

Using Claude Desktop as the MCP host, the HR Assistant exposes tools through a Python MCP server. LangGraph orchestrates the multi-step onboarding workflow, while SQLAlchemy and SQLite manage persistent HR data.

## Key Features

- **Employee Management:** Create, retrieve, list, and deactivate employee records.
- **Department Management:** Retrieve department information and employee counts.
- **Automated Onboarding:** Execute a multi-step onboarding workflow using LangGraph.
- **IT Provisioning:** Automatically create tickets for laptop provisioning, email account setup, and software access.
- **Meeting Management:** Schedule employee orientation meetings and manage meeting statuses.
- **Welcome Email Drafting:** Generate personalized welcome email drafts for new employees.
- **Human Approval:** Require explicit approval before sending welcome emails.
- **MCP Integration:** Expose HR operations as tools accessible through Claude Desktop.
- **Persistent Storage:** Store employee records, departments, IT tickets, and meetings using SQLite.

## System Architecture

```mermaid
flowchart TD
    A[User] --> B[Claude Desktop]
    B --> C[Python MCP Server]
    C --> D[HR Assistant Tools]
    D --> E[LangGraph Onboarding Workflow]

    E --> F[Employee Management]
    E --> G[IT Ticket Management]
    E --> H[Welcome Email Drafting]
    E --> I[Meeting Scheduling]

    F --> J[(SQLite Database)]
    G --> J
    H --> K[Email Integration]
    I --> J
```

## Technology Stack

| Category | Technologies |
|---|---|
| Programming Language | Python |
| AI Orchestration | LangGraph |
| Agent Communication | Model Context Protocol (MCP) |
| AI Interface | Claude Desktop |
| Database | SQLite |
| ORM | SQLAlchemy |
| Data Validation | Pydantic |
| Email Integration | Python SMTP |
| Environment Management | uv |
| Configuration | python-dotenv |

## LangGraph Onboarding Workflow

The onboarding process is implemented as a sequential LangGraph workflow.

```mermaid
flowchart TD
    A([Start]) --> B[Create Employee Record]
    B --> C[Create IT Provisioning Tickets]
    C --> D[Prepare Welcome Email]
    D --> E[Schedule Orientation Meeting]
    E --> F[Generate Onboarding Summary]
    F --> G([End])
```

### Workflow Steps

1. **Employee Creation:** Create a new employee record with personal and employment details.
2. **IT Provisioning:** Generate three IT tickets:
   - Laptop Provisioning
   - Email Account Setup
   - Software Access
3. **Welcome Email:** Prepare a personalized welcome email draft.
4. **Orientation Scheduling:** Schedule an employee orientation meeting.
5. **Onboarding Summary:** Generate a summary of completed tasks and pending actions.

The workflow keeps email sending separate from email preparation, allowing HR to retain control over the communication process.

## Available MCP Tools

### Employee Management
- `create_new_employee`
- `get_employee`
- `list_employees`
- `deactivate_employee`

### Department Management
- `list_departments`
- `department_employee_count`

### Onboarding
- `start_employee_onboarding`
- `prepare_welcome_email`
- `send_approved_email`

### IT Ticket Management
- `create_it_ticket`
- `get_it_ticket`
- `list_it_tickets`
- `employee_it_tickets`
- `change_it_ticket_status`

### Meeting Management
- `schedule_employee_meeting`
- `employee_meetings`
- `list_all_meetings`
- `change_meeting_status`

The MCP server also provides an onboarding checklist resource and an intern onboarding prompt.

## Project Structure

```text
hr-assistant/
│
├── data/
│   └── hr_assistant.db
│
├── src/
│   └── hr_assistant/
│       ├── database/
│       │   ├── base.py
│       │   ├── connection.py
│       │   ├── init_db.py
│       │   └── seed.py
│       │
│       ├── integrations/
│       │   └── email_service.py
│       │
│       ├── models/
│       │   ├── department.py
│       │   ├── employee.py
│       │   ├── it_ticket.py
│       │   └── meeting.py
│       │
│       ├── schemas/
│       │   ├── meeting.py
│       │   └── ticket.py
│       │
│       ├── services/
│       │   ├── department_service.py
│       │   ├── employee_service.py
│       │   ├── meeting_service.py
│       │   └── ticket_service.py
│       │
│       ├── workflows/
│       │   ├── onboarding_state.py
│       │   └── onboarding_graph.py
│       │
│       └── server.py
│
├── .env.example
├── .gitignore
├── pyproject.toml
├── uv.lock
└── README.md
```

## Installation and Setup

### 1. Clone the Repository

```bash
git clone https://github.com/YOUR_USERNAME/hr-assistant.git
cd hr-assistant
```

### 2. Create a Virtual Environment

```bash
uv venv
source .venv/bin/activate
```

### 3. Install Dependencies

```bash
uv sync
```

If dependencies are not fully captured in the project configuration, install them using:

```bash
uv add "mcp[cli]" sqlalchemy pydantic python-dotenv langgraph
```

### 4. Configure Environment Variables

Create a `.env` file in the project root.

```env
SMTP_EMAIL=your_gmail_address@gmail.com
SMTP_APP_PASSWORD=your_gmail_app_password
```

Email credentials are optional for running the onboarding workflow and preparing email drafts. Configure valid SMTP credentials to enable email sending.

Never commit your `.env` file or expose credentials publicly.

### 5. Initialize the Database

Run:

```bash
PYTHONPATH=src python -m hr_assistant.database.init_db
```

If you use the seed module to populate sample departments and employees:

```bash
PYTHONPATH=src python -m hr_assistant.database.seed
```

### 6. Run the MCP Server

```bash
PYTHONPATH=src python -m hr_assistant.server
```

The MCP server communicates through standard input/output and is intended to be launched by an MCP host such as Claude Desktop.

## Claude Desktop Configuration

Add the following MCP server configuration to your Claude Desktop configuration file:

```json
{
  "mcpServers": {
    "hr-assistant": {
      "command": "/bin/zsh",
      "args": [
        "-lc",
        "cd /ABSOLUTE/PATH/TO/hr-assistant && export PYTHONPATH=src && exec .venv/bin/python -m hr_assistant.server"
      ]
    }
  }
}
```

Replace `/ABSOLUTE/PATH/TO/hr-assistant` with your local project directory.

Restart Claude Desktop and enable the HR Assistant MCP connection.

You can then interact with the HR system using natural-language requests.

## Example Usage

A user can request:

> Onboard a new AI/ML intern joining next Monday. Create the employee record, generate IT provisioning tickets, prepare a welcome email, and schedule an orientation meeting.

Claude Desktop can invoke the `start_employee_onboarding` MCP tool, which executes the LangGraph workflow and returns an onboarding summary.

The resulting workflow coordinates employee creation, IT ticket generation, email preparation, and orientation scheduling.

## Security and Human Approval

- Sensitive configuration is stored in environment variables.
- The `.env` file is excluded from version control.
- Welcome emails are prepared as drafts.
- Email sending requires an explicit approval phrase.
- Database operations are handled through dedicated service modules.

## Future Improvements

- Google Calendar integration for real calendar scheduling.
- Automated IT provisioning through external IT management APIs.
- Role-based access control for HR operations.
- Audit logging for onboarding activities.
- Workflow retry and recovery mechanisms.
- Improved email delivery monitoring.
- Web-based HR dashboard.

## Learning Outcomes

This project demonstrates practical implementation of:

- Building MCP servers and exposing custom tools.
- Connecting conversational AI interfaces to backend services.
- Designing multi-step workflows using LangGraph.
- Structuring Python applications using service and model layers.
- Managing relational data using SQLAlchemy and SQLite.
- Implementing human approval in agentic workflows.
- Integrating external services through modular Python components.

## Author

**Rahul Yadav**

GitHub: https://github.com/rahulyadav1999

LinkedIn: https://linkedin.com/in/rahul-yadav-nethula

---

*Built as a hands-on project exploring Agentic AI, MCP, and workflow automation.*