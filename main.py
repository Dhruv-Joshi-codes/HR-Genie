from fastapi import Depends, HTTPException, status 
from fastapi import FastAPI
from fastapi.security import HTTPBasic, HTTPBasicCredentials
from fastapi.responses import JSONResponse
from lang_graph.lg_graph import build_graph
from fastapi.responses import JSONResponse
from secrets import compare_digest
import os 
from dotenv import load_dotenv
from pydantic import BaseModel
from typing import Optional
# from fastapi import UploadFile, Form 
# from fastapi.security import OAuth2PasswordBearer
# from jose import JWTError, jwt 


# Load environment variables
# load_dotenv()
# SECRET_KEY = os.getenv("SECRET_KEY")
# ALGORITHM = os.getenv("ALGORITHM")

# # OAuth2 scheme for token-based authentication
# oauth2_scheme = OAuth2PasswordBearer(tokenUrl="token")

# def verify_token(token: str = Depends(oauth2_scheme)):
#     try:
#         payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
#         user_email = payload.get("sub")
#         if user_email is None:
#             raise HTTPException(status_code=401, detail="Invalid credentials")
#         return user_email
#     except JWTError:
#         raise HTTPException(status_code=401, detail="Invalid credentials")
app = FastAPI(title="HR Management API", description="API for managing employee requests and queries.")

graph = build_graph()

security = HTTPBasic()
# --- Load environment variables ---security = HTTPBasic()
load_dotenv()
VALID_USERNAME = os.getenv("VALID_USERNAME")
VALID_PASSWORD = os.getenv("VALID_PASSWORD")

# Auth checker
def authenticate(credentials: HTTPBasicCredentials = Depends(security)) -> str:
    correct_username = compare_digest(credentials.username, VALID_USERNAME)
    correct_password = compare_digest(credentials.password, VALID_PASSWORD)

    if not (correct_username and correct_password):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid credentials",
            headers={"WWW-Authenticate": "Basic"},
        )
    return credentials.username

# Protected route
@app.get("/")
def read_root(username: str = Depends(authenticate)):
    return {"message": f"Welcome to FastAPI,{username}"}

@app.get("/sample queries")
async def detail():
    return {
        "message": "Welcome to the Leave Management API. Use the /query endpoint to process your requests and /upload to append data",
        "syntax": {
            "query": "What is my leave balance?",
            "email": "ex@example.com",
            "start_date": "2023-10-01",
            "end_date": "2023-10-05"                   
        },
        "queries": {
            "1": "What is alice@example.com leave balance?",
            "2": "list company policies",
            "3": "What are the upcoming holidays?",
            "4": "Can bob@example.com apply for leave",
            "5": "What is alice@example.com work from home balance?",               
            "6": "apply leave for alice@example.com from 2023-10-01 to 2023-10-05",
            "7": "list all employees",
            "8": "details of employee alice@example.com",
            "9": "add holiday of 'murunga' on '2025-12-23'",
            "10": "add employee name james smith, email james@example.com, leave balance 10, package 5, department Engineering, position Software Tester",
            "11": "add policy title Health Insurance with content 'Company provides health insurance to all employees.'"
        },
        "tools":{
            "get_leave_balance, apply_leave, list_upcoming_holidays, list_policies, get_wfh_balance, can_apply_leave, list_all_employees, get_employee_details ",
        }
        }

@app.post("/query")
async def process_query(data: dict, username: str = Depends(authenticate)):
    output = await graph.ainvoke({
        "query": data["query"],
        "email": data.get("email"),
        "start_date": data.get("start_date"),
        "end_date": data.get("end_date"),
        "balance": data.get("balance"),
        "date_str": data.get("date_str"),
        "name": data.get("name"),
        "package": data.get("package"),
        "department": data.get("department"),
        "position": data.get("position"),
        "content": data.get("content"),
        "leave_balance": data.get("leave_balance"),
        "title": data.get("title")
         
    })
    return JSONResponse(content={"response": output.get("result", "No result")})

# @app.post("/upload")
# async def upload_tool_handler(data: dict, username: str = Depends(authenticate)):
#     output = await graph.ainvoke({
#         "query": data["query"],
#         "email": data.get("email"),
#         "balance": data.get("balance"),
#         "date_str": data.get("date_str"),
#         "name": data.get("name"),
#         "package": data.get("package"),
#         "department": data.get("department"),
#         "position": data.get("position"),
#         "content": data.get("content"),
#         "leave_balance": data.get("leave_balance"),
#         "title": data.get("title")
#     })
#     return JSONResponse(content={"response": output.get("result", "No result")})

class UpdateInput(BaseModel):
    query: str
    email: Optional[str] = None
    id: Optional[int] = None
    name: Optional[str] = None
    balance: Optional[int] = None
    date_str: Optional[str] = None
    package: Optional[float] = None
    department: Optional[str] = None
    position: Optional[str] = None
    content: Optional[str] = None
    leave_balance: Optional[int] = None
    title: Optional[str] = None
    date: Optional[str] = None

@app.put("/update")
async def update_tool_handler(data: UpdateInput, username: str = Depends(authenticate)):
    output = await graph.ainvoke(data.dict())
    return JSONResponse(content={"response": output.get("result", "No result")})


# @app.post("/upload")
# async def upload_resume_employee(email: str, file: UploadFile):
#     """
#     Uploads a resume for an employee and saves it to the database.
#     Args:
#         email (str): Employee's email address.
#         file (UploadFile): The resume file to upload.
#     Returns:
#         dict: Confirmation message and file path.
#     """
#     try:
#         result = upload_resume_employee(email=email, file=file)
#         return JSONResponse(content={"message": result})
#     except Exception as e:
#         return JSONResponse(content={"error": str(e)}, status_code=500)
    
