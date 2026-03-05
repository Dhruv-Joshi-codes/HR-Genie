from langchain_core.tools import tool
from db import SessionLocal
from models import Employee, LeaveRequest, Holiday, Policy, Get_wfh, Policy
from datetime import date
from typing import Optional 

@tool
def get_leave_balance(email: str) -> str:
    """Retrieve the leave balance for an employee."""
    db = SessionLocal()
    emp = db.query(Employee).filter(Employee.email == email).first()
    if not emp:
        return "Employee not found"
    return f"{emp.name} has {emp.leave_balance} days of leave remaining."

@tool
def apply_leave(email: str, start_date: str, end_date: str) -> str:
    """Apply for leave for an employee."""
    db = SessionLocal()
    emp = db.query(Employee).filter(Employee.email == email).first()
    if not emp:
        return "Employee not found"
    
    start = date.fromisoformat(start_date)
    end = date.fromisoformat(end_date)
    days = (end - start).days + 1

    if emp.leave_balance < days:
        return "Insufficient leave balance."

    leave = LeaveRequest(employee_id=emp.id, start_date=start, end_date=end, status="Pending")
    emp.leave_balance -= days
    db.add(leave)
    db.commit()
    return f"Leave request for {days} days submitted successfully."

@tool
def list_upcoming_holidays() -> str:
    """
    List all holidays occurring today or in the future.
    Returns a formatted string of holiday names and dates.
    """
    try:
        with SessionLocal() as db:
            today = date.today()
            holidays = db.query(Holiday).filter(Holiday.date >= today).order_by(Holiday.date).all()
            
            if not holidays:
                return "No upcoming holidays found."
            
            holiday_list = [f"{holiday.name} on {holiday.date}" for holiday in holidays]
            return (holiday_list)
    except Exception as e:
        return f"Error retrieving holidays: {str(e)}"
    

@tool
def list_policies() -> str:
    """List all company policies."""
    db = SessionLocal()
    policies = db.query(Policy).all()
    return ([f"{p.title}: {p.content[:100]}..." for p in policies]) 


@tool
def get_wfh_balance(email: str) -> str:
    """
    Fetches the remaining Work-From-Home (WFH) balance for an employee.

    Args:
        email (str): Employee's email address.

    Returns:
        str: Message stating how many WFH days remain.
    """
    db = SessionLocal()
    emp = db.query(Get_wfh).filter(Get_wfh.email == email).first()
    if not emp:
        return "No WFH record found for this employee."
    return f"{emp.name} has {emp.balance} Work-From-Home days remaining."



    
@tool
def can_apply_leave(email: str) -> str:
    """
    Checks if an employee can apply for leave.
    Returns 'Yes' if leave balance > 0, else 'No'.

    Args:
        email (str): Employee's email.

    Returns:
        str: "Yes" if eligible, otherwise "No".
    """
    db = SessionLocal()
    emp = db.query(Employee).filter(Employee.email == email).first()
    
    if not emp:
        return "No (Employee with email {email} not found)"
    
    if emp.leave_balance > 0:
        return f"Yes ,{emp.leave_balance} days of leave remaining"
    else:
        return f"No"
    

@tool
def list_all_employees() -> str:
    """
    Lists all employees with basic details (id, name, email, department, position).

    Returns:
        str: Formatted employee list.
    """
    db = SessionLocal()
    employees = db.query(Employee).all()
    if not employees:
        return "No employees found."

    result_lines = [
        f"ID: {emp.id}, Name: {emp.name}, Email: {emp.email}, Department: {emp.department}, Position: {emp.position}"
        for emp in employees
    ]
    return "\n".join(result_lines)



@tool
def get_employee_details(email: str) -> str:
    """
    Fetch full employee details using their email address.

    Args:
        email (str): The employee's email.

    Returns:
        str: Employee details including ID, Name, Email, Department, Position, Package, and Leave Balance.
    """
    db = SessionLocal()
    emp = db.query(Employee).filter(Employee.email == email).first()
    if not emp:
        return f"No employee found with email {email}."
    
    details = [
        f"ID: {emp.id}",
        f"Name: {emp.name}",
        f"Email: {emp.email}",
        f"Department: {emp.department}",
        f"Position: {emp.position}",
        f"Package: {emp.package} LPA",
        f"Leave Balance: {emp.leave_balance} days"
    ]
    return details

@tool
def add_holiday(name: str, date_str: str) -> str:
    """
    Adds a new holiday to the database.

    Args:
    name (str): Name of the holiday (e.g., "Diwali").
    date_str (str): Date of the holiday in YYYY-MM-DD format.

    Returns:
    str: Success or error message.
    """

    db = SessionLocal()
    try:
        holiday_date = date.fromisoformat(date_str)
        holiday = Holiday(name=name, date=holiday_date)
        db.add(holiday)
        db.commit()
        return f"✅ Holiday '{name}' added on {holiday_date}."
    except Exception as e:
       db.rollback()
       return f"❌ Error adding holiday: {str(e)}"
    finally:
       db.close()
    


@tool
def add_policy(title: str, content: str) -> str:
    """
    Adds a new company policy.
    """
    db = SessionLocal()
    try:
        from models import Policy
        policy = Policy(title=title, content=content)
        db.add(policy)
        db.commit()
        return f"✅ Policy '{title}' added successfully."
    except Exception as e:
        db.rollback()
        return f"❌ Error adding policy: {str(e)}"
    finally:
        db.close()

@tool
def add_employee(name: str, email: str, leave_balance: int, package: int, department: str, position: str) -> str:
    """
    Adds a new employee to the Employees table.
    Args:
        name (str): Name of the employee.
        email (str): Email of the employee.
        leave_balance (int): Initial leave balance for the employee.
        package (int): Salary package of the employee.
        department (str): Department of the employee.
        position (str): Position of the employee.
        
    Returns:
       str: Success or error message.

    """
    db = SessionLocal()
    try:
        from models import Employee  # Ensure the correct import
        employee = Employee(
            name=name,
            email=email,
            leave_balance=leave_balance,
            package=package,
            department=department,
            position=position
        )
        db.add(employee)
        db.commit()
        return f"✅ Employee '{name}' added successfully."
    except Exception as e:
        db.rollback()
        return f"❌ Error adding employee: {str(e)}"
    finally:
        db.close()


@tool
def update_employee(email: str, name: Optional[str] = None, leave_balance: Optional[int] = None, package: Optional[int] = None, department: Optional[str] = None, position: Optional[str] = None) -> str:
    """
    Updates an existing employee's details.

    Args:
        email (str): Email of the employee to update.
        name (Optional[str]): New name for the employee (if provided).
        leave_balance (Optional[int]): New leave balance for the employee (if provided).
        package (Optional[int]): New salary package for the employee (if provided).
        department (Optional[str]): New department for the employee (if provided).
        position (Optional[str]): New position for the employee (if provided).

    Returns:
        str: Success or error message.
    """
    db = SessionLocal()
    try:
        emp = db.query(Employee).filter(Employee.email == email).first()
        if not emp:
            return f"❌ Employee with email {email} not found."
        
        if name is not None:
            emp.name = name
        if leave_balance is not None:
            emp.leave_balance = leave_balance
        if package is not None:
            emp.package = package
        if department is not None:
            emp.department = department
        if position is not None:
            emp.position = position
        db.add(emp) 
        db.commit()
        return f"✅ Employee '{emp.name}' updated successfully."
    except Exception as e:
        db.rollback()
        return f"❌ Error updating employee: {str(e)}" 
    finally:
        db.close()


# @tool
# def upload_resume(email: str = Form(...), file: UploadFile = None):
#     """ Uploads a resume for an employee and saves it to the database. 
#     Args: 
#         email (str): Employee's email address.
#         file (UploadFile): The resume file to upload.
#     Returns:
#         dict: Confirmation message and file path.
#     """

#     db = SessionLocal()
#     emp = db.query(Employee).filter(Employee.email == email).first()
#     if not emp:
#         raise HTTPException(status_code=404, detail="Employee not found")
    
#     if not file:
#         raise HTTPException(status_code=400, detail="No file uploaded")
    
#     # Save file into query/resumes
#     save_path = os.path.join(UPLOAD_DIR, file.filename)
#     with open(save_path, "wb") as f:
#         f.write(file.read())

#     # Store metadata in MySQL
#     resume = Resume(
#         employee_id=emp.id,
#         file_name=file.filename,
#         file_type=file.content_type,
#         file_path=save_path
#     )
#     db.add(resume)
#     db.commit()
#     return {"message": "Resume uploaded successfully", "file_path": save_path}




# @tool
# def get_resume(email: str) -> str:
#     """
#     Fetches the latest uploaded resume (S3 link) for the given employee email.
#     """
#     db = SessionLocal()
#     emp = db.query(Employee).filter(Employee.email == email).first()
#     if not emp:
#         return f"No employee found with email {email}."

#     resume = db.query(Resume).filter(Resume.employee_id == emp.id).order_by(Resume.uploaded_at.desc()).first()
#     if not resume:
#         return f"No resume found for {email}."
    
#     return f"Latest resume for {emp.name}: {resume.file_name} (Uploaded at: {resume.uploaded_at})\nDownload link: {resume.file_data}"  

