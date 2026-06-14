from app.extensions import db
from app.models import AuditLog, Attachment, MedicalHistory, Patient, Prescription, User, Visit


def register_shell_context(app):
    @app.shell_context_processor
    def make_shell_context():
        return {
            "db": db,
            "User": User,
            "Patient": Patient,
            "Visit": Visit,
            "Prescription": Prescription,
            "MedicalHistory": MedicalHistory,
            "Attachment": Attachment,
            "AuditLog": AuditLog,
        }
