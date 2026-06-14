from flask import Blueprint, flash, redirect, render_template, request, url_for
from flask_login import current_user

from app.audit.services import audit
from app.extensions import db
from app.models import Prescription, PrescriptionItem, Visit
from app.utils.security import role_required

prescriptions_bp = Blueprint("prescriptions", __name__)


@prescriptions_bp.route("/visits/<int:visit_id>/prescriptions/new", methods=["GET", "POST"])
@role_required("admin", "doctor")
def new_prescription(visit_id):
    visit = Visit.query.get_or_404(visit_id)
    if request.method == "POST":
        prescription = Prescription(
            patient_id=visit.patient_id,
            visit_id=visit.id,
            doctor_id=current_user.id,
            notes=request.form.get("notes"),
        )
        medicines = request.form.getlist("medicine_name")
        dosages = request.form.getlist("dosage")
        frequencies = request.form.getlist("frequency")
        durations = request.form.getlist("duration")
        instructions = request.form.getlist("special_instructions")
        for idx, medicine in enumerate(medicines):
            if medicine.strip():
                prescription.items.append(
                    PrescriptionItem(
                        medicine_name=medicine.strip(),
                        dosage=dosages[idx],
                        frequency=frequencies[idx],
                        duration=durations[idx],
                        special_instructions=instructions[idx],
                    )
                )
        db.session.add(prescription)
        db.session.flush()
        audit("create", "Prescription", prescription.id)
        db.session.commit()
        flash("Prescription saved.", "success")
        return redirect(url_for("prescriptions.print_prescription", prescription_id=prescription.id))
    return render_template("prescriptions/form.html", visit=visit)


@prescriptions_bp.get("/prescriptions/<int:prescription_id>/print")
@role_required("admin", "doctor", "receptionist")
def print_prescription(prescription_id):
    prescription = Prescription.query.get_or_404(prescription_id)
    audit("print", "Prescription", prescription.id)
    db.session.commit()
    return render_template("prescriptions/print.html", prescription=prescription)
