import uuid
from pathlib import Path

from flask import Blueprint, current_app, flash, redirect, request, send_file, url_for
from flask_login import current_user
from werkzeug.utils import secure_filename

from app.audit.services import audit
from app.extensions import db
from app.models import Attachment, Patient
from app.utils.security import role_required

attachments_bp = Blueprint("attachments", __name__)

ALLOWED_EXTENSIONS = {"pdf", "png", "jpg", "jpeg", "webp", "txt", "doc", "docx"}


def allowed_file(filename):
    return "." in filename and filename.rsplit(".", 1)[1].lower() in ALLOWED_EXTENSIONS


@attachments_bp.post("/patients/<int:patient_id>/attachments")
@role_required("admin", "doctor", "receptionist")
def upload_attachment(patient_id):
    patient = Patient.query.get_or_404(patient_id)
    uploaded = request.files.get("file")
    if not uploaded or not uploaded.filename:
        flash("Choose a file to upload.", "warning")
        return redirect(url_for("patients.patient_detail", patient_id=patient.id))
    if not allowed_file(uploaded.filename):
        flash("Unsupported file type.", "danger")
        return redirect(url_for("patients.patient_detail", patient_id=patient.id))

    original_name = secure_filename(uploaded.filename)
    stored_name = f"{uuid.uuid4().hex}_{original_name}"
    upload_dir = Path(current_app.config["UPLOAD_FOLDER"]) / str(patient.id)
    upload_dir.mkdir(parents=True, exist_ok=True)
    file_path = upload_dir / stored_name
    uploaded.save(file_path)

    attachment = Attachment(
        patient_id=patient.id,
        file_name=original_name,
        stored_name=stored_name,
        file_path=str(file_path),
        file_type=uploaded.mimetype,
        uploaded_by_id=current_user.id,
    )
    db.session.add(attachment)
    db.session.flush()
    audit("upload", "Attachment", attachment.id)
    db.session.commit()
    flash("Attachment uploaded.", "success")
    return redirect(url_for("patients.patient_detail", patient_id=patient.id))


@attachments_bp.get("/attachments/<int:attachment_id>/download")
@role_required("admin", "doctor")
def download_attachment(attachment_id):
    attachment = Attachment.query.get_or_404(attachment_id)
    audit("download", "Attachment", attachment.id)
    db.session.commit()
    return send_file(
        attachment.file_path,
        as_attachment=True,
        download_name=attachment.file_name,
        mimetype=attachment.file_type,
    )
