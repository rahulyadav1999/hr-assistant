
from datetime import date
from hr_assistant.services.employee_service import get_employee_by_id
from hr_assistant.services.employee_service import update_employee
from hr_assistant.services.employee_service import create_employee
from hr_assistant.services.employee_service import delete_employee
from hr_assistant.services.employee_service import get_all_employees
from hr_assistant.services.employee_service import get_employees_by_status
from hr_assistant.services.employee_service import get_employees_by_department
from hr_assistant.services.department_service import get_department_by_id
from hr_assistant.services.department_service import get_employee_count_by_department


def test_create_employee():
    employee = create_employee(
        employee_id="EMP004",
        first_name="John",
        last_name="Wilson",
        email="john.wilson@example.com",
        employment_type="intern",
        designation="Software Engineering Intern",
        department_id=2,
        joining_date=date(2026, 12, 15),
        reporting_manager_id=2,
    )

    print("\nEmployee created successfully!")
    print(f"Employee ID: {employee.employee_id}")
    print(f"Name: {employee.first_name} {employee.last_name}")
    print(f"Email: {employee.email}")
    print(f"Designation: {employee.designation}")

def test_get_employee():
    employee = get_employee_by_id("EMP004")

    if employee:
        print("\nEmployee found!")
        print(f"Name: {employee.first_name} {employee.last_name}")
        print(f"Email: {employee.email}")
        print(f"Designation: {employee.designation}")
    else:
        print("Employee not found.")


def test_update_employee():
    employee = update_employee(
        employee_id="EMP004",
        designation="Junior Software Engineer",
    )

    print("\nEmployee updated successfully!")
    print(f"Employee ID: {employee.employee_id}")
    print(f"Name: {employee.first_name} {employee.last_name}")
    print(f"New Designation: {employee.designation}")

def test_delete_employee():
    employee = delete_employee("EMP004")

    print("\nEmployee deactivated successfully!")
    print(f"Employee ID: {employee.employee_id}")
    print(f"Name: {employee.first_name} {employee.last_name}")
    print(f"Status: {employee.status}")

def test_get_all_employees():
    employees = get_all_employees()

    print(f"\nTotal employees: {len(employees)}")

    for employee in employees:
        print(
            f"{employee.employee_id} | "
            f"{employee.first_name} {employee.last_name} | "
            f"{employee.designation} | "
            f"{employee.status}"
        )    

def test_get_employees_by_status():
    employees = get_employees_by_status("active")

    print(f"\nActive employees: {len(employees)}")

    for employee in employees:
        print(
            f"{employee.employee_id} | "
            f"{employee.first_name} {employee.last_name} | "
            f"{employee.designation}"
        )        
def test_get_employees_by_department():
    employees = get_employees_by_department(2)

    print(f"\nEngineering employees: {len(employees)}")

    for employee in employees:
        print(
            f"{employee.employee_id} | "
            f"{employee.first_name} {employee.last_name} | "
            f"{employee.designation}"
        )

from hr_assistant.services.department_service import get_all_departments


def test_get_all_departments():
    departments = get_all_departments()

    print(f"\nTotal departments: {len(departments)}")

    for department in departments:
        print(
            f"ID: {department.id} | "
            f"Name: {department.name} | "
            f"Description: {department.description}"
        )


def test_get_department_by_id():
    department = get_department_by_id(2)

    if department:
        print("\nDepartment found!")
        print(f"ID: {department.id}")
        print(f"Name: {department.name}")
        print(f"Description: {department.description}")
    else:
        print("Department not found.")

def test_get_employee_count_by_department():
    count = get_employee_count_by_department(2)

    print(f"\nEngineering employee count: {count}")
      
if __name__ == "__main__":
    test_get_employee_count_by_department()    
