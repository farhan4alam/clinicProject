from datetime import date

from app.extensions import db
from app.models import Patient


def next_patient_code():
    last = Patient.query.order_by(Patient.id.desc()).first()
    next_id = (last.id + 1) if last else 1
    return f"PAT-{date.today().year}-{next_id:06d}"


def create_patient(data, created_by_id=None):
    patient = Patient(
        patient_code=data.get("patient_code") or next_patient_code(),
        full_name=data["full_name"].strip(),
        age=data.get("age"),
        gender=data.get("gender"),
        mobile_number=data.get("mobile_number"),
        address=data.get("address"),
        blood_group=data.get("blood_group"),
        emergency_contact=data.get("emergency_contact"),
        created_by_id=created_by_id,
    )
    db.session.add(patient)
    return patient


def search_patients(query=None, mobile=None, patient_code=None):
    q = Patient.query
    if query:
        q = q.filter(Patient.full_name.ilike(f"%{query}%"))
    if mobile:
        q = q.filter(Patient.mobile_number.ilike(f"%{mobile}%"))
    if patient_code:
        q = q.filter(Patient.patient_code.ilike(f"%{patient_code}%"))
    return q.order_by(Patient.created_at.desc())
