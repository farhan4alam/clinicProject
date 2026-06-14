from flask import Flask

from app.config import Config
from app.extensions import csrf, db, login_manager, migrate


def create_app(config_class=Config):
    app = Flask(__name__)
    app.config.from_object(config_class)

    db.init_app(app)
    migrate.init_app(app, db)
    login_manager.init_app(app)
    csrf.init_app(app)

    login_manager.login_view = "auth.login"
    login_manager.login_message_category = "warning"

    from app.models import User

    @login_manager.user_loader
    def load_user(user_id):
        return db.session.get(User, int(user_id))

    from app.auth.routes import auth_bp
    from app.patients.routes import patients_bp
    from app.visits.routes import visits_bp
    from app.prescriptions.routes import prescriptions_bp
    from app.medical_history.routes import medical_history_bp
    from app.reports.routes import reports_bp
    from app.admin.routes import admin_bp
    from app.attachments.routes import attachments_bp
    from app.api.v1.routes import api_bp

    app.register_blueprint(auth_bp)
    app.register_blueprint(patients_bp)
    app.register_blueprint(visits_bp)
    app.register_blueprint(prescriptions_bp)
    app.register_blueprint(medical_history_bp)
    app.register_blueprint(reports_bp)
    app.register_blueprint(admin_bp)
    app.register_blueprint(attachments_bp)
    app.register_blueprint(api_bp, url_prefix="/api/v1")

    from app.shell import register_shell_context
    from app.cli import register_cli

    register_shell_context(app)
    register_cli(app)

    @app.errorhandler(403)
    def forbidden(error):
        return ("Permission denied", 403)

    @app.errorhandler(404)
    def not_found(error):
        return ("Not found", 404)

    return app
