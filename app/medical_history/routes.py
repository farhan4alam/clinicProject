from flask import Blueprint, flash, redirect, render_template, request, url_for
from flask_login import current_user

from app.audit.services import audit
from app.extensions import db
from app.models import MedicalHistory, Patient
from app.utils.security import role_required

medical_history_bp = Blueprint("medical_history", __name__)


@medical_history_bp.route("/patients/<int:patient_id>/medical-history/new", methods=["GET", "POST"])
@role_required("admin", "doctor")
def new_history(patient_id):
    patient = Patient.query.get_or_404(patient_id)
    if request.method == "POST":
        history = MedicalHistory(
            patient_id=patient.id,
            chief_complaints=request.form.get("chief_complaints"),
            symptoms=request.form.get("symptoms"),
            diagnosis=request.form.get("diagnosis"),
            allergies=request.form.get("allergies"),
            chronic_diseases=request.form.get("chronic_diseases"),
            previous_conditions=request.form.get("previous_conditions"),
            created_by_id=current_user.id,
        )
        db.session.add(history)
        db.session.flush()
        audit("create", "MedicalHistory", history.id)
        db.session.commit()
        flash("Medical history added.", "success")
        return redirect(url_for("patients.patient_detail", patient_id=patient.id))
    return render_template("patients/history_form.html", patient=patient)
