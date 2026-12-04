from sqlalchemy import Column, Date, ForeignKey, Integer, Numeric, String, func
from app.database import Base


class Teacher(Base):
    """SQLAlchemy model for the teachers table."""

    __tablename__ = "teachers"

    id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    name = Column(String(100), nullable=False)
    email = Column(String(150), unique=True, nullable=False)
    phone = Column(String(20), nullable=True)
    subject = Column(String(100), nullable=False)
    salary = Column(Numeric(10, 2), nullable=True)
    joined_date = Column(Date, server_default=func.current_date())


class Student(Base):
    """SQLAlchemy model for the students table."""

    __tablename__ = "students"

    id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    name = Column(String(100), nullable=False)
    email = Column(String(150), unique=True, nullable=False)
    phone = Column(String(20), nullable=True)
    age = Column(Integer, nullable=True)
    grade = Column(String(50), nullable=False)
    teacher_id = Column(Integer, ForeignKey("teachers.id", ondelete="SET NULL"), nullable=True)
    joined_date = Column(Date, server_default=func.current_date())
