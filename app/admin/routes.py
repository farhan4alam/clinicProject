from flask import Blueprint, flash, redirect, render_template, request, url_for

from app.audit.services import audit
from app.extensions import db
from app.models import AuditLog, User
from app.utils.security import role_required

admin_bp = Blueprint("admin", __name__)


@admin_bp.route("/admin/users", methods=["GET", "POST"])
@role_required("admin")
def users():
    if request.method == "POST":
        user = User(
            full_name=request.form["full_name"],
            email=request.form["email"].strip().lower(),
            role=request.form["role"],
        )
        user.set_password(request.form["password"])
        db.session.add(user)
        db.session.flush()
        audit("create", "User", user.id)
        db.session.commit()
        flash("User created.", "success")
        return redirect(url_for("admin.users"))
    return render_template("admin/users.html", users=User.query.order_by(User.full_name).all())


@admin_bp.get("/admin/audit-logs")
@role_required("admin")
def audit_logs():
    logs = AuditLog.query.order_by(AuditLog.created_at.desc()).limit(200).all()
    return render_template("admin/audit_logs.html", logs=logs)
