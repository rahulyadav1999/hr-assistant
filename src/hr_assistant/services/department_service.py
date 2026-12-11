from sqlalchemy import func

from hr_assistant.database.connection import SessionLocal
from hr_assistant.models.department import Department
from hr_assistant.models.employee import Employee

def get_all_departments() -> list[Department]:
    with SessionLocal() as session:
        departments = session.query(Department).all()
        return departments

def get_department_by_id(department_id: int) -> Department | None:
    with SessionLocal() as session:
        department = session.get(Department, department_id)

        return department    

def get_employee_count_by_department(department_id: int) -> int:
    with SessionLocal() as session:
        department = session.get(Department, department_id)

        if department is None:
            raise ValueError("Department does not exist.")

        count = (
            session.query(func.count(Employee.id))
            .filter(Employee.department_id == department_id)
            .scalar()
        )

        return count
    