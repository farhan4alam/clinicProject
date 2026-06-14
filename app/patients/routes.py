from flask import Blueprint, flash, redirect, render_template, request, url_for
from flask_login import current_user, login_required

from app.audit.services import audit
from app.extensions import db
from app.models import Patient
from app.patients.services import create_patient, search_patients
from app.utils.security import role_required

patients_bp = Blueprint("patients", __name__)


@patients_bp.get("/dashboard")
@login_required
def dashboard():
    counts = {
        "patients": Patient.query.count(),
    }
    recent_patients = Patient.query.order_by(Patient.created_at.desc()).limit(8).all()
    return render_template("patients/dashboard.html", counts=counts, recent_patients=recent_patients)


@patients_bp.route("/patients", methods=["GET"])
@login_required
def list_patients():
    patients = search_patients(
        query=request.args.get("name"),
        mobile=request.args.get("mobile"),
        patient_code=request.args.get("patient_id"),
    ).limit(100).all()
    return render_template("patients/list.html", patients=patients)


@patients_bp.route("/patients/new", methods=["GET", "POST"])
@role_required("admin", "receptionist")
def new_patient():
    if request.method == "POST":
        try:
            patient = create_patient(request.form, current_user.id)
            db.session.flush()
            audit("create", "Patient", patient.id)
            db.session.commit()
            flash("Patient registered successfully.", "success")
            return redirect(url_for("patients.patient_detail", patient_id=patient.id))
        except Exception as exc:
            db.session.rollback()
            flash(f"Could not create patient: {exc}", "danger")
    return render_template("patients/form.html", patient=None)


@patients_bp.route("/patients/<int:patient_id>")
@login_required
def patient_detail(patient_id):
    patient = Patient.query.get_or_404(patient_id)
    audit("view", "Patient", patient.id)
    db.session.commit()
    return render_template("patients/detail.html", patient=patient)
