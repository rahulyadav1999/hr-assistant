
from hr_assistant.database.base import Base
from hr_assistant.database.connection import engine

from hr_assistant.models.department import Department
from hr_assistant.models.employee import Employee
from hr_assistant.models.it_ticket import ITTicket
from hr_assistant.models.meeting import Meeting


def init_db():
    Base.metadata.create_all(bind=engine)
    print("HR Assistant database initialized successfully!")


if __name__ == "__main__":
    init_db()
