from datetime import date, datetime
from decimal import Decimal

from flask_login import UserMixin
from werkzeug.security import check_password_hash, generate_password_hash

from app.extensions import db

IdType = db.BigInteger().with_variant(db.Integer, "sqlite")


class TimestampMixin:
    created_at = db.Column(db.DateTime, nullable=False, default=datetime.utcnow)
    updated_at = db.Column(
        db.DateTime, nullable=False, default=datetime.utcnow, onupdate=datetime.utcnow
    )


class User(UserMixin, TimestampMixin, db.Model):
    __tablename__ = "users"

    id = db.Column(IdType, primary_key=True)
    full_name = db.Column(db.String(150), nullable=False)
    email = db.Column(db.String(150), nullable=False, unique=True, index=True)
    password_hash = db.Column(db.Text, nullable=False)
    role = db.Column(db.String(30), nullable=False, index=True)
    is_active = db.Column(db.Boolean, nullable=False, default=True)

    visits = db.relationship("Visit", back_populates="doctor", foreign_keys="Visit.doctor_id")

    def set_password(self, password):
        self.password_hash = generate_password_hash(password)

    def check_password(self, password):
        return check_password_hash(self.password_hash, password)


class Patient(TimestampMixin, db.Model):
    __tablename__ = "patients"

    id = db.Column(IdType, primary_key=True)
    patient_code = db.Column(db.String(30), nullable=False, unique=True, index=True)
    full_name = db.Column(db.String(150), nullable=False, index=True)
    age = db.Column(db.Integer)
    gender = db.Column(db.String(20))
    mobile_number = db.Column(db.String(20), index=True)
    address = db.Column(db.Text)
    blood_group = db.Column(db.String(10))
    emergency_contact = db.Column(db.String(50))
    registration_date = db.Column(db.Date, nullable=False, default=date.today)
    created_by_id = db.Column(IdType, db.ForeignKey("users.id"))

    visits = db.relationship("Visit", back_populates="patient", cascade="all, delete-orphan")
    medical_histories = db.relationship(
        "MedicalHistory", back_populates="patient", cascade="all, delete-orphan"
    )
    prescriptions = db.relationship(
        "Prescription", back_populates="patient", cascade="all, delete-orphan"
    )
    attachments = db.relationship(
        "Attachment", back_populates="patient", cascade="all, delete-orphan"
    )


class MedicalHistory(TimestampMixin, db.Model):
    __tablename__ = "medical_histories"

    id = db.Column(IdType, primary_key=True)
    patient_id = db.Column(IdType, db.ForeignKey("patients.id"), nullable=False)
    chief_complaints = db.Column(db.Text)
    symptoms = db.Column(db.Text)
    diagnosis = db.Column(db.Text)
    allergies = db.Column(db.Text)
    chronic_diseases = db.Column(db.Text)
    previous_conditions = db.Column(db.Text)
    created_by_id = db.Column(IdType, db.ForeignKey("users.id"))

    patient = db.relationship("Patient", back_populates="medical_histories")


class Visit(TimestampMixin, db.Model):
    __tablename__ = "visits"

    id = db.Column(IdType, primary_key=True)
    patient_id = db.Column(IdType, db.ForeignKey("patients.id"), nullable=False)
    doctor_id = db.Column(IdType, db.ForeignKey("users.id"))
    visit_date = db.Column(db.DateTime, nullable=False, default=datetime.utcnow, index=True)
    doctor_notes = db.Column(db.Text)
    diagnosis = db.Column(db.Text)
    follow_up_date = db.Column(db.Date)
    consultation_fee = db.Column(db.Numeric(10, 2), nullable=False, default=Decimal("0.00"))

    patient = db.relationship("Patient", back_populates="visits")
    doctor = db.relationship("User", back_populates="visits", foreign_keys=[doctor_id])
    prescriptions = db.relationship("Prescription", back_populates="visit")
    attachments = db.relationship("Attachment", back_populates="visit")


class Prescription(TimestampMixin, db.Model):
    __tablename__ = "prescriptions"

    id = db.Column(IdType, primary_key=True)
    patient_id = db.Column(IdType, db.ForeignKey("patients.id"), nullable=False)
    visit_id = db.Column(IdType, db.ForeignKey("visits.id"))
    doctor_id = db.Column(IdType, db.ForeignKey("users.id"))
    prescription_date = db.Column(db.DateTime, nullable=False, default=datetime.utcnow)
    notes = db.Column(db.Text)

    patient = db.relationship("Patient", back_populates="prescriptions")
    visit = db.relationship("Visit", back_populates="prescriptions")
    doctor = db.relationship("User", foreign_keys=[doctor_id])
    items = db.relationship(
        "PrescriptionItem", back_populates="prescription", cascade="all, delete-orphan"
    )


class PrescriptionItem(db.Model):
    __tablename__ = "prescription_items"

    id = db.Column(IdType, primary_key=True)
    prescription_id = db.Column(
        IdType, db.ForeignKey("prescriptions.id"), nullable=False
    )
    medicine_name = db.Column(db.String(150), nullable=False)
    dosage = db.Column(db.String(100))
    frequency = db.Column(db.String(100))
    duration = db.Column(db.String(100))
    special_instructions = db.Column(db.Text)

    prescription = db.relationship("Prescription", back_populates="items")


class Attachment(TimestampMixin, db.Model):
    __tablename__ = "attachments"

    id = db.Column(IdType, primary_key=True)
    patient_id = db.Column(IdType, db.ForeignKey("patients.id"), nullable=False)
    visit_id = db.Column(IdType, db.ForeignKey("visits.id"))
    file_name = db.Column(db.String(255), nullable=False)
    stored_name = db.Column(db.String(255), nullable=False)
    file_path = db.Column(db.Text, nullable=False)
    file_type = db.Column(db.String(100))
    uploaded_by_id = db.Column(IdType, db.ForeignKey("users.id"))

    patient = db.relationship("Patient", back_populates="attachments")
    visit = db.relationship("Visit", back_populates="attachments")


class AuditLog(db.Model):
    __tablename__ = "audit_logs"

    id = db.Column(IdType, primary_key=True)
    user_id = db.Column(IdType, db.ForeignKey("users.id"))
    action = db.Column(db.String(80), nullable=False)
    entity_type = db.Column(db.String(80), nullable=False)
    entity_id = db.Column(db.String(80))
    ip_address = db.Column(db.String(80))
    user_agent = db.Column(db.Text)
    details = db.Column(db.Text)
    created_at = db.Column(db.DateTime, nullable=False, default=datetime.utcnow, index=True)

    user = db.relationship("User")
