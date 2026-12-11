
from datetime import date

from sqlalchemy.exc import IntegrityError

from hr_assistant.database.connection import SessionLocal
from hr_assistant.models.employee import Employee
from hr_assistant.models.department import Department


VALID_EMPLOYMENT_TYPES = {
    "full_time",
    "intern",
    "contractor",
    "part_time",
}


def create_employee(
    employee_id: str,
    first_name: str,
    last_name: str,
    email: str,
    employment_type: str,
    designation: str,
    department_id: int,
    joining_date: date,
    reporting_manager_id: int | None = None,
) -> Employee:

    if employment_type not in VALID_EMPLOYMENT_TYPES:
        raise ValueError("Invalid employment type.")

    with SessionLocal() as session:
        department = session.get(Department, department_id)

        if department is None:
            raise ValueError("Department does not exist.")

        if reporting_manager_id is not None:
            manager = session.get(Employee, reporting_manager_id)

            if manager is None:
                raise ValueError("Reporting manager does not exist.")

        employee = Employee(
            employee_id=employee_id,
            first_name=first_name,
            last_name=last_name,
            email=email,
            employment_type=employment_type,
            designation=designation,
            department_id=department_id,
            joining_date=joining_date,
            reporting_manager_id=reporting_manager_id,
        )

        try:
            session.add(employee)
            session.commit()
            session.refresh(employee)

            return employee

        except IntegrityError:
            session.rollback()
            raise ValueError(
                "Employee ID or email already exists."
            )

def get_employee_by_id(employee_id: str) -> Employee | None:
    with SessionLocal() as session:
        employee = (
            session.query(Employee)
            .filter(Employee.employee_id == employee_id)
            .first()
        )

        return employee

def update_employee(
    employee_id: str,
    designation: str | None = None,
    department_id: int | None = None,
) -> Employee:

    with SessionLocal() as session:
        employee = (
            session.query(Employee)
            .filter(Employee.employee_id == employee_id)
            .first()
        )

        if employee is None:
            raise ValueError("Employee not found.")

        if department_id is not None:
            department = session.get(Department, department_id)

            if department is None:
                raise ValueError("Department does not exist.")

            employee.department_id = department_id

        if designation is not None:
            employee.designation = designation

        session.commit()
        session.refresh(employee)

        return employee    

def delete_employee(employee_id: str) -> Employee:
    with SessionLocal() as session:
        employee = (
            session.query(Employee)
            .filter(Employee.employee_id == employee_id)
            .first()
        )

        if employee is None:
            raise ValueError("Employee not found.")

        employee.status = "inactive"

        session.commit()
        session.refresh(employee)

        return employee    

def get_all_employees() -> list[Employee]:
    with SessionLocal() as session:
        employees = session.query(Employee).all()

        return employees

def get_employees_by_status(status: str) -> list[Employee]:
    if status not in {"active", "inactive"}:
        raise ValueError("Status must be 'active' or 'inactive'.")

    with SessionLocal() as session:
        employees = (
            session.query(Employee)
            .filter(Employee.status == status)
            .all()
        )

        return employees        

def get_employees_by_department(department_id: int) -> list[Employee]:
    with SessionLocal() as session:
        department = session.get(Department, department_id)

        if department is None:
            raise ValueError("Department does not exist.")

        employees = (
            session.query(Employee)
            .filter(Employee.department_id == department_id)
            .all()
        )

        return employees

      