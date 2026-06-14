from datetime import datetime

from flask import Blueprint, flash, redirect, render_template, request, url_for
from flask_login import current_user

from app.audit.services import audit
from app.extensions import db
from app.models import Patient, User, Visit
from app.utils.security import role_required

visits_bp = Blueprint("visits", __name__)


@visits_bp.route("/patients/<int:patient_id>/visits/new", methods=["GET", "POST"])
@role_required("admin", "doctor", "receptionist")
def new_visit(patient_id):
    patient = Patient.query.get_or_404(patient_id)
    doctors = User.query.filter(User.role.in_(["doctor", "admin"]), User.is_active.is_(True)).all()
    if request.method == "POST":
        follow_up = request.form.get("follow_up_date")
        visit = Visit(
            patient_id=patient.id,
            doctor_id=request.form.get("doctor_id") or current_user.id,
            doctor_notes=request.form.get("doctor_notes"),
            diagnosis=request.form.get("diagnosis"),
            follow_up_date=datetime.strptime(follow_up, "%Y-%m-%d").date() if follow_up else None,
            consultation_fee=request.form.get("consultation_fee") or 0,
        )
        db.session.add(visit)
        db.session.flush()
        audit("create", "Visit", visit.id)
        db.session.commit()
        flash("Visit recorded.", "success")
        return redirect(url_for("patients.patient_detail", patient_id=patient.id))
    return render_template("visits/form.html", patient=patient, doctors=doctors)


@visits_bp.get("/visits/<int:visit_id>")
@role_required("admin", "doctor", "receptionist")
def visit_detail(visit_id):
    visit = Visit.query.get_or_404(visit_id)
    return render_template("visits/detail.html", visit=visit)
