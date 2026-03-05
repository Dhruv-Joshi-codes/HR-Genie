from sqlalchemy import Column, Integer, String, Date, Enum, create_engine, Text, DateTime, ForeignKey, LargeBinary
from db import Base
from sqlalchemy.sql import func
import os
from dotenv import load_dotenv

load_dotenv()
DATABASE_URL = os.getenv("DATABASE_URL")

engine = create_engine(DATABASE_URL)

class Employee(Base):
    __tablename__ = "employees"
    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(100))
    email = Column(String(100), unique=True)
    leave_balance = Column(Integer, default=30)
    package = Column(Integer, default=7)
    department = Column(String(50), default="General")
    position = Column(String(50), default="engineer")


class LeaveRequest(Base):
    __tablename__ = "leave_request"
    id = Column(Integer, primary_key=True, index=True)
    employee_id = Column(Integer)
    start_date = Column(Date)
    end_date = Column(Date)
    status = Column(Enum("Pending", "Approved", "Rejected"))


class Holiday(Base):
    __tablename__ = "holidays"
    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(100), nullable=False)
    date = Column(Date, nullable=False)

class Policy(Base):
    __tablename__ = "policies"
    id = Column(Integer, primary_key=True, index=True)
    title = Column(String(100))
    content = Column(Text)

class Get_wfh(Base):
    __tablename__ = "wfh_balance"
    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(100))
    email = Column(String(100), unique=True)
    balance = Column(Integer, default=30)

class Resume(Base):
    __tablename__ = "resumes"

    id = Column(Integer, primary_key=True, index=True)
    employee_id = Column(Integer, ForeignKey("employees.id"), nullable=False)
    file_name = Column(String(255), nullable=False)
    file_type = Column(String(50), nullable=False)
    file_data = Column(LargeBinary, nullable=False)  # Actual resume content
    uploaded_at = Column(DateTime(timezone=True), server_default=func.now())

Base.metadata.create_all(bind=engine)