
from datetime import date

from hr_assistant.database.connection import SessionLocal
from hr_assistant.models.department import Department
from hr_assistant.models.employee import Employee


def seed_database():
    with SessionLocal() as session:
        # Avoid inserting duplicate sample data
        if session.query(Department).first():
            print("Sample data already exists.")
            return

        hr = Department(
            name="Human Resources",
            description="Handles employee relations and HR operations",
        )

        engineering = Department(
            name="Engineering",
            description="Handles software development and engineering",
        )

        data_science = Department(
            name="Data Science",
            description="Handles AI, ML, and data science projects",
        )

        session.add_all([hr, engineering, data_science])
        session.flush()

        hr_manager = Employee(
            employee_id="EMP001",
            first_name="Sarah",
            last_name="Johnson",
            email="sarah.johnson@example.com",
            employment_type="full_time",
            designation="HR Manager",
            department_id=hr.id,
            joining_date=date(2023, 1, 10),
        )

        engineering_manager = Employee(
            employee_id="EMP002",
            first_name="David",
            last_name="Smith",
            email="david.smith@example.com",
            employment_type="full_time",
            designation="Engineering Manager",
            department_id=engineering.id,
            joining_date=date(2022, 6, 15),
        )

        session.add_all([hr_manager, engineering_manager])
        session.flush()

        intern = Employee(
            employee_id="EMP003",
            first_name="Alex",
            last_name="Brown",
            email="alex.brown@example.com",
            employment_type="intern",
            designation="AI/ML Intern",
            department_id=data_science.id,
            joining_date=date(2026, 12, 14),
            reporting_manager_id=engineering_manager.id,
        )

        session.add(intern)
        session.commit()

        print("Sample HR data inserted successfully!")


if __name__ == "__main__":
    seed_database()
