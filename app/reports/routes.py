from flask import Blueprint, render_template

from app.audit.services import audit
from app.extensions import db
from app.models import Patient
from app.utils.security import role_required

reports_bp = Blueprint("reports", __name__)


@reports_bp.get("/patients/<int:patient_id>/report")
@role_required("admin", "doctor")
def patient_report(patient_id):
    patient = Patient.query.get_or_404(patient_id)
    audit("report", "Patient", patient.id)
    db.session.commit()
    return render_template("reports/patient_report.html", patient=patient)
