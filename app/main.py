from fastapi import Depends, FastAPI, HTTPException, status
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy.orm import Session

from app.database import get_db
from app.email_service import EmailSendError, send_email_via_smtp
from app.models import Student, Teacher
from app.schemas import (
    EmailRequest,
    EmailResponse,
    StudentCreate,
    StudentResponse,
    StudentUpdate,
    TeacherCreate,
    TeacherResponse,
    TeacherUpdate,
)

app = FastAPI(
    title="Tution-Center-API",
    description="REST API for managing Teachers and Students in MySQL (tution_centre).",
    version="1.0.0",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.get("/health", tags=["Health"])
def health_check():
    return {"status": "ok", "service": "Tution-Center-API"}


# ==================== TEACHERS CRUD ====================

@app.post("/teachers", response_model=TeacherResponse, status_code=status.HTTP_201_CREATED, tags=["Teachers"])
def create_teacher(payload: TeacherCreate, db: Session = Depends(get_db)):
    if db.query(Teacher).filter(Teacher.email == payload.email).first():
        raise HTTPException(status_code=400, detail="A teacher with this email already exists.")
    teacher = Teacher(**payload.model_dump())
    db.add(teacher)
    db.commit()
    db.refresh(teacher)
    return teacher


@app.get("/teachers", response_model=list[TeacherResponse], tags=["Teachers"])
def get_teachers(db: Session = Depends(get_db)):
    return db.query(Teacher).all()


@app.get("/teachers/{teacher_id}", response_model=TeacherResponse, tags=["Teachers"])
def get_teacher(teacher_id: int, db: Session = Depends(get_db)):
    teacher = db.query(Teacher).filter(Teacher.id == teacher_id).first()
    if not teacher:
        raise HTTPException(status_code=404, detail="Teacher not found.")
    return teacher


@app.put("/teachers/{teacher_id}", response_model=TeacherResponse, tags=["Teachers"])
def update_teacher(teacher_id: int, payload: TeacherUpdate, db: Session = Depends(get_db)):
    teacher = db.query(Teacher).filter(Teacher.id == teacher_id).first()
    if not teacher:
        raise HTTPException(status_code=404, detail="Teacher not found.")

    updates = payload.model_dump(exclude_unset=True)
    if "email" in updates and updates["email"] != teacher.email:
        if db.query(Teacher).filter(Teacher.email == updates["email"]).first():
            raise HTTPException(status_code=400, detail="A teacher with this email already exists.")

    for key, value in updates.items():
        setattr(teacher, key, value)
    db.commit()
    db.refresh(teacher)
    return teacher


@app.delete("/teachers/{teacher_id}", tags=["Teachers"])
def delete_teacher(teacher_id: int, db: Session = Depends(get_db)):
    teacher = db.query(Teacher).filter(Teacher.id == teacher_id).first()
    if not teacher:
        raise HTTPException(status_code=404, detail="Teacher not found.")
    db.delete(teacher)
    db.commit()
    return {"status": "deleted", "id": teacher_id}


# ==================== STUDENTS CRUD ====================

@app.post("/students", response_model=StudentResponse, status_code=status.HTTP_201_CREATED, tags=["Students"])
def create_student(payload: StudentCreate, db: Session = Depends(get_db)):
    if db.query(Student).filter(Student.email == payload.email).first():
        raise HTTPException(status_code=400, detail="A student with this email already exists.")
    if payload.teacher_id is not None:
        if not db.query(Teacher).filter(Teacher.id == payload.teacher_id).first():
            raise HTTPException(status_code=404, detail="Assigned teacher_id not found.")

    student = Student(**payload.model_dump())
    db.add(student)
    db.commit()
    db.refresh(student)
    return student


@app.get("/students", response_model=list[StudentResponse], tags=["Students"])
def get_students(db: Session = Depends(get_db)):
    return db.query(Student).all()


@app.get("/students/{student_id}", response_model=StudentResponse, tags=["Students"])
def get_student(student_id: int, db: Session = Depends(get_db)):
    student = db.query(Student).filter(Student.id == student_id).first()
    if not student:
        raise HTTPException(status_code=404, detail="Student not found.")
    return student


@app.put("/students/{student_id}", response_model=StudentResponse, tags=["Students"])
def update_student(student_id: int, payload: StudentUpdate, db: Session = Depends(get_db)):
    student = db.query(Student).filter(Student.id == student_id).first()
    if not student:
        raise HTTPException(status_code=404, detail="Student not found.")

    updates = payload.model_dump(exclude_unset=True)
    if "email" in updates and updates["email"] != student.email:
        if db.query(Student).filter(Student.email == updates["email"]).first():
            raise HTTPException(status_code=400, detail="A student with this email already exists.")
    if "teacher_id" in updates and updates["teacher_id"] is not None:
        if not db.query(Teacher).filter(Teacher.id == updates["teacher_id"]).first():
            raise HTTPException(status_code=404, detail="Assigned teacher_id not found.")

    for key, value in updates.items():
        setattr(student, key, value)
    db.commit()
    db.refresh(student)
    return student


@app.delete("/students/{student_id}", tags=["Students"])
def delete_student(student_id: int, db: Session = Depends(get_db)):
    student = db.query(Student).filter(Student.id == student_id).first()
    if not student:
        raise HTTPException(status_code=404, detail="Student not found.")
    db.delete(student)
    db.commit()
    return {"status": "deleted", "id": student_id}


# ==================== SMTP EMAIL ====================

@app.post("/send-email", response_model=EmailResponse, tags=["Email"])
def send_email(payload: EmailRequest):
    try:
        send_email_via_smtp(
            to_email=payload.to,
            subject=payload.subject,
            body=payload.message,
        )
    except EmailSendError as exc:
        raise HTTPException(status_code=502, detail=str(exc)) from exc

    return EmailResponse(status="success", message=f"Email sent to {payload.to}.")
