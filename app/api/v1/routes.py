from flask import Blueprint, jsonify, request
from flask_login import current_user, login_required

from app.audit.services import audit
from app.extensions import csrf, db
from app.models import MedicalHistory, Patient, Prescription, PrescriptionItem, Visit
from app.patients.services import create_patient, search_patients
from app.utils.security import role_required

api_bp = Blueprint("api", __name__)
csrf.exempt(api_bp)


def patient_json(patient):
    return {
        "id": patient.id,
        "patient_code": patient.patient_code,
        "full_name": patient.full_name,
        "age": patient.age,
        "gender": patient.gender,
        "mobile_number": patient.mobile_number,
        "address": patient.address,
        "blood_group": patient.blood_group,
        "emergency_contact": patient.emergency_contact,
        "registration_date": patient.registration_date.isoformat(),
    }


@api_bp.get("/health")
def health():
    return jsonify({"status": "ok"})


@api_bp.post("/patients")
@role_required("admin", "receptionist")
def api_create_patient():
    data = request.get_json(force=True)
    if not data.get("full_name"):
        return jsonify({"error": "full_name is required"}), 400
    patient = create_patient(data, current_user.id)
    db.session.flush()
    audit("api_create", "Patient", patient.id)
    db.session.commit()
    return jsonify(patient_json(patient)), 201


@api_bp.get("/patients")
@login_required
def api_list_patients():
    patients = search_patients(
        query=request.args.get("name"),
        mobile=request.args.get("mobile"),
        patient_code=request.args.get("patient_id"),
    ).limit(100).all()
    return jsonify([patient_json(patient) for patient in patients])


@api_bp.get("/patients/<int:patient_id>")
@login_required
def api_patient_detail(patient_id):
    patient = Patient.query.get_or_404(patient_id)
    return jsonify(patient_json(patient))


@api_bp.put("/patients/<int:patient_id>")
@role_required("admin", "receptionist")
def api_update_patient(patient_id):
    patient = Patient.query.get_or_404(patient_id)
    data = request.get_json(force=True)
    allowed = {
        "full_name",
        "age",
        "gender",
        "mobile_number",
        "address",
        "blood_group",
        "emergency_contact",
    }
    for key in allowed:
        if key in data:
            setattr(patient, key, data[key])
    audit("api_update", "Patient", patient.id)
    db.session.commit()
    return jsonify(patient_json(patient))


@api_bp.delete("/patients/<int:patient_id>")
@role_required("admin")
def api_delete_patient(patient_id):
    patient = Patient.query.get_or_404(patient_id)
    audit("api_delete", "Patient", patient.id)
    db.session.delete(patient)
    db.session.commit()
    return jsonify({"status": "deleted"})


@api_bp.post("/patients/<int:patient_id>/medical-history")
@role_required("admin", "doctor")
def api_create_history(patient_id):
    Patient.query.get_or_404(patient_id)
    data = request.get_json(force=True)
    history = MedicalHistory(patient_id=patient_id, created_by_id=current_user.id, **data)
    db.session.add(history)
    db.session.flush()
    audit("api_create", "MedicalHistory", history.id)
    db.session.commit()
    return jsonify({"id": history.id}), 201


@api_bp.get("/patients/<int:patient_id>/medical-history")
@role_required("admin", "doctor")
def api_list_history(patient_id):
    patient = Patient.query.get_or_404(patient_id)
    return jsonify(
        [
            {
                "id": h.id,
                "chief_complaints": h.chief_complaints,
                "symptoms": h.symptoms,
                "diagnosis": h.diagnosis,
                "allergies": h.allergies,
                "chronic_diseases": h.chronic_diseases,
                "previous_conditions": h.previous_conditions,
                "created_at": h.created_at.isoformat(),
            }
            for h in patient.medical_histories
        ]
    )


@api_bp.post("/patients/<int:patient_id>/visits")
@role_required("admin", "doctor", "receptionist")
def api_create_visit(patient_id):
    Patient.query.get_or_404(patient_id)
    data = request.get_json(force=True)
    visit = Visit(
        patient_id=patient_id,
        doctor_id=data.get("doctor_id") or current_user.id,
        doctor_notes=data.get("doctor_notes"),
        diagnosis=data.get("diagnosis"),
        consultation_fee=data.get("consultation_fee") or 0,
    )
    db.session.add(visit)
    db.session.flush()
    audit("api_create", "Visit", visit.id)
    db.session.commit()
    return jsonify({"id": visit.id}), 201


@api_bp.get("/patients/<int:patient_id>/visits")
@role_required("admin", "doctor", "receptionist")
def api_list_visits(patient_id):
    patient = Patient.query.get_or_404(patient_id)
    return jsonify(
        [
            {
                "id": v.id,
                "visit_date": v.visit_date.isoformat(),
                "doctor_notes": v.doctor_notes,
                "diagnosis": v.diagnosis,
                "follow_up_date": v.follow_up_date.isoformat() if v.follow_up_date else None,
                "consultation_fee": str(v.consultation_fee),
            }
            for v in patient.visits
        ]
    )


@api_bp.get("/visits/<int:visit_id>")
@role_required("admin", "doctor", "receptionist")
def api_visit_detail(visit_id):
    visit = Visit.query.get_or_404(visit_id)
    return jsonify(
        {
            "id": visit.id,
            "patient_id": visit.patient_id,
            "doctor_id": visit.doctor_id,
            "visit_date": visit.visit_date.isoformat(),
            "doctor_notes": visit.doctor_notes,
            "diagnosis": visit.diagnosis,
            "follow_up_date": visit.follow_up_date.isoformat() if visit.follow_up_date else None,
            "consultation_fee": str(visit.consultation_fee),
        }
    )


@api_bp.put("/visits/<int:visit_id>")
@role_required("admin", "doctor")
def api_update_visit(visit_id):
    visit = Visit.query.get_or_404(visit_id)
    data = request.get_json(force=True)
    for key in {"doctor_notes", "diagnosis", "consultation_fee"}:
        if key in data:
            setattr(visit, key, data[key])
    audit("api_update", "Visit", visit.id)
    db.session.commit()
    return jsonify({"id": visit.id})


@api_bp.post("/visits/<int:visit_id>/prescriptions")
@role_required("admin", "doctor")
def api_create_prescription(visit_id):
    visit = Visit.query.get_or_404(visit_id)
    data = request.get_json(force=True)
    prescription = Prescription(
        patient_id=visit.patient_id,
        visit_id=visit.id,
        doctor_id=current_user.id,
        notes=data.get("notes"),
    )
    for item in data.get("items", []):
        prescription.items.append(PrescriptionItem(**item))
    db.session.add(prescription)
    db.session.flush()
    audit("api_create", "Prescription", prescription.id)
    db.session.commit()
    return jsonify({"id": prescription.id}), 201


@api_bp.get("/patients/<int:patient_id>/prescriptions")
@role_required("admin", "doctor", "receptionist")
def api_list_prescriptions(patient_id):
    patient = Patient.query.get_or_404(patient_id)
    return jsonify(
        [
            {
                "id": p.id,
                "visit_id": p.visit_id,
                "doctor_id": p.doctor_id,
                "prescription_date": p.prescription_date.isoformat(),
                "notes": p.notes,
                "items": [
                    {
                        "medicine_name": i.medicine_name,
                        "dosage": i.dosage,
                        "frequency": i.frequency,
                        "duration": i.duration,
                        "special_instructions": i.special_instructions,
                    }
                    for i in p.items
                ],
            }
            for p in patient.prescriptions
        ]
    )


@api_bp.get("/prescriptions/<int:prescription_id>")
@role_required("admin", "doctor", "receptionist")
def api_prescription_detail(prescription_id):
    prescription = Prescription.query.get_or_404(prescription_id)
    return jsonify(
        {
            "id": prescription.id,
            "patient_id": prescription.patient_id,
            "visit_id": prescription.visit_id,
            "doctor_id": prescription.doctor_id,
            "prescription_date": prescription.prescription_date.isoformat(),
            "notes": prescription.notes,
            "items": [
                {
                    "medicine_name": i.medicine_name,
                    "dosage": i.dosage,
                    "frequency": i.frequency,
                    "duration": i.duration,
                    "special_instructions": i.special_instructions,
                }
                for i in prescription.items
            ],
        }
    )


@api_bp.get("/patients/<int:patient_id>/full-history")
@role_required("admin", "doctor")
def api_full_history(patient_id):
    patient = Patient.query.get_or_404(patient_id)
    return jsonify(
        {
            "patient": patient_json(patient),
            "medical_history": [
                {
                    "id": h.id,
                    "chief_complaints": h.chief_complaints,
                    "symptoms": h.symptoms,
                    "diagnosis": h.diagnosis,
                    "allergies": h.allergies,
                    "chronic_diseases": h.chronic_diseases,
                    "previous_conditions": h.previous_conditions,
                    "created_at": h.created_at.isoformat(),
                }
                for h in patient.medical_histories
            ],
            "visits": [
                {
                    "id": v.id,
                    "visit_date": v.visit_date.isoformat(),
                    "doctor_notes": v.doctor_notes,
                    "diagnosis": v.diagnosis,
                    "follow_up_date": v.follow_up_date.isoformat() if v.follow_up_date else None,
                    "consultation_fee": str(v.consultation_fee),
                }
                for v in patient.visits
            ],
            "prescriptions": [
                {
                    "id": p.id,
                    "prescription_date": p.prescription_date.isoformat(),
                    "notes": p.notes,
                    "items": [
                        {
                            "medicine_name": i.medicine_name,
                            "dosage": i.dosage,
                            "frequency": i.frequency,
                            "duration": i.duration,
                            "special_instructions": i.special_instructions,
                        }
                        for i in p.items
                    ],
                }
                for p in patient.prescriptions
            ],
        }
    )
