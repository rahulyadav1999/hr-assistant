
from datetime import date

from sqlalchemy import Date, ForeignKey, String
from sqlalchemy.orm import Mapped, mapped_column, relationship

from hr_assistant.database.base import Base


class Employee(Base):
    __tablename__ = "employees"

    id: Mapped[int] = mapped_column(primary_key=True)

    employee_id: Mapped[str] = mapped_column(
        String(20), unique=True, nullable=False
    )

    first_name: Mapped[str] = mapped_column(String(100), nullable=False)
    last_name: Mapped[str] = mapped_column(String(100), nullable=False)

    email: Mapped[str] = mapped_column(
        String(255), unique=True, nullable=False
    )

    employment_type: Mapped[str] = mapped_column(
        String(30), nullable=False
    )

    designation: Mapped[str] = mapped_column(String(100), nullable=False)

    department_id: Mapped[int] = mapped_column(
        ForeignKey("departments.id"), nullable=False
    )

    joining_date: Mapped[date] = mapped_column(Date, nullable=False)

    reporting_manager_id: Mapped[int | None] = mapped_column(
        ForeignKey("employees.id"), nullable=True
    )

    status: Mapped[str] = mapped_column(
        String(20), default="active", nullable=False
    )

    department = relationship("Department")
    reporting_manager = relationship(
        "Employee",
        remote_side="Employee.id",
        foreign_keys=[reporting_manager_id],
    )
