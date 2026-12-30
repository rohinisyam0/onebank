from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field
from typing import Literal
from .database import connect, init_db

app = FastAPI(title="OneBank Demo API", version="1.0.0")
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Demo only. Restrict to the deployed frontend origin in production.
    allow_credentials=False,
    allow_methods=["GET", "POST"],
    allow_headers=["Content-Type"],
)

init_db()
with connect() as conn:
    conn.execute("""CREATE TABLE IF NOT EXISTS loan_enquiries (
      id INTEGER PRIMARY KEY AUTOINCREMENT, student_name TEXT NOT NULL,
      email TEXT NOT NULL, college TEXT NOT NULL, course TEXT NOT NULL,
      course_year TEXT NOT NULL, estimated_fee REAL NOT NULL,
      preferred_bank TEXT NOT NULL, status TEXT NOT NULL DEFAULT 'Saved in OneBank demo',
      created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP)""")
    conn.execute("""CREATE TABLE IF NOT EXISTS demand_letter_records (
      id INTEGER PRIMARY KEY AUTOINCREMENT, loan_reference TEXT NOT NULL,
      bank_name TEXT NOT NULL, college TEXT NOT NULL, semester TEXT NOT NULL,
      amount REAL NOT NULL, filename TEXT NOT NULL,
      status TEXT NOT NULL DEFAULT 'Received by OneBank demo',
      created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP)""")
    conn.commit()

Category = Literal[
    "Account transition", "KYC guidance", "Personal details",
    "Scholarship payment", "Salary payment", "UPI transaction"
]

class RequestCreate(BaseModel):
    category: Category
    title: str = Field(min_length=3, max_length=100)
    description: str = Field(min_length=5, max_length=1000)

class AskRequest(BaseModel):
    question: str = Field(min_length=2, max_length=500)

@app.get("/health")
def health():
    return {"status": "ok", "mode": "demo"}

@app.get("/api/requests")
def list_requests():
    with connect() as conn:
        rows = conn.execute(
            "SELECT id, category, title, description, status, created_at FROM requests ORDER BY id DESC"
        ).fetchall()
    return [dict(row) for row in rows]

@app.post("/api/requests", status_code=201)
def create_request(payload: RequestCreate):
    with connect() as conn:
        cur = conn.execute(
            "INSERT INTO requests(category, title, description) VALUES (?, ?, ?)",
            (payload.category, payload.title.strip(), payload.description.strip())
        )
        conn.commit()
        row = conn.execute(
            "SELECT id, category, title, description, status, created_at FROM requests WHERE id = ?",
            (cur.lastrowid,)
        ).fetchone()
    return dict(row)

@app.get("/api/requests/{request_id}")
def get_request(request_id: int):
    with connect() as conn:
        row = conn.execute(
            "SELECT id, category, title, description, status, created_at FROM requests WHERE id = ?",
            (request_id,)
        ).fetchone()
    if row is None:
        raise HTTPException(status_code=404, detail="Request not found")
    return dict(row)

@app.post("/api/assistant")
def assistant(payload: AskRequest):
    q = payload.question.lower()
    if "kyc" in q or "know your customer" in q:
        answer = "KYC steps depend on your bank and account type. Check the bank's official app or website for its current document list and update process. Never share OTPs, PINs, passwords, or identity documents in this demo."
    elif "upi" in q or "pending" in q or "failed" in q:
        answer = "Check the transaction status in your official UPI app and bank statement. Save the transaction reference number privately. Use the app's official dispute/help flow or your bank's official support channel. Never share your UPI PIN or OTP."
    elif "scholarship" in q:
        answer = "Check the scholarship portal status, beneficiary/bank details shown there, and any official payment reference. Contact the scholarship authority or bank through verified channels if it remains unresolved."
    elif "salary" in q:
        answer = "Check your payslip, employer payroll status, and bank statement. Ask your payroll team for the payment reference, then contact your bank through its official support channel if needed."
    elif "18" in q or "minor" in q or "adult" in q:
        answer = "When an account holder turns 18, the bank may require updated KYC and operating instructions. Requirements vary by bank and account type. Contact your bank using its official website or branch."
    else:
        answer = "I can provide general guidance about KYC, account transition, scholarship or salary payment issues, and UPI complaints. Requirements vary, so verify next steps through your bank's official channels."
    return {"answer": answer, "notice": "General information only; not a bank decision or financial service."}


from pydantic import BaseModel, Field

class LoanEnquiry(BaseModel):
    student_name: str = Field(min_length=2, max_length=100)
    email: str = Field(min_length=5, max_length=150)
    college: str = Field(min_length=2, max_length=150)
    course: str = Field(min_length=2, max_length=150)
    course_year: str = Field(min_length=1, max_length=50)
    estimated_fee: float = Field(gt=0, le=100000000)
    preferred_bank: str = Field(min_length=2, max_length=100)

class DemandLetterRecord(BaseModel):
    loan_reference: str = Field(min_length=2, max_length=80)
    bank_name: str = Field(min_length=2, max_length=100)
    college: str = Field(min_length=2, max_length=150)
    semester: str = Field(min_length=1, max_length=50)
    amount: float = Field(gt=0, le=100000000)
    filename: str = Field(min_length=3, max_length=180)

@app.get("/api/education-loans")
def get_education_loans():
    with connect() as conn:
        return [dict(x) for x in conn.execute("SELECT * FROM loan_enquiries ORDER BY id DESC")]

@app.post("/api/education-loans", status_code=201)
def create_education_loan(payload: LoanEnquiry):
    with connect() as conn:
        cur = conn.execute(
            """INSERT INTO loan_enquiries(student_name,email,college,course,course_year,estimated_fee,preferred_bank)
               VALUES(?,?,?,?,?,?,?)""",
            (payload.student_name, payload.email, payload.college, payload.course,
             payload.course_year, payload.estimated_fee, payload.preferred_bank))
        conn.commit()
        return dict(conn.execute("SELECT * FROM loan_enquiries WHERE id=?", (cur.lastrowid,)).fetchone())

@app.get("/api/demand-letters")
def get_demand_letters():
    with connect() as conn:
        return [dict(x) for x in conn.execute("SELECT * FROM demand_letter_records ORDER BY id DESC")]

@app.post("/api/demand-letters", status_code=201)
def create_demand_letter(payload: DemandLetterRecord):
    # Demo stores metadata only. No file is uploaded and no bank is contacted.
    with connect() as conn:
        cur = conn.execute(
            """INSERT INTO demand_letter_records(loan_reference,bank_name,college,semester,amount,filename)
               VALUES(?,?,?,?,?,?)""",
            (payload.loan_reference, payload.bank_name, payload.college,
             payload.semester, payload.amount, payload.filename))
        conn.commit()
        return dict(conn.execute("SELECT * FROM demand_letter_records WHERE id=?", (cur.lastrowid,)).fetchone())
