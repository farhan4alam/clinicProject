import click
from flask import current_app

from app.extensions import db
from app.models import User


def register_cli(app):
    @app.cli.command("init-db")
    def init_db():
        db.create_all()
        click.echo("Database tables created.")

    @app.cli.command("create-admin")
    @click.option("--name", default="Clinic Admin")
    @click.option("--email", prompt=True)
    @click.option("--password", prompt=True, hide_input=True, confirmation_prompt=True)
    def create_admin(name, email, password):
        if User.query.filter_by(email=email.lower()).first():
            click.echo("User already exists.")
            return
        user = User(full_name=name, email=email.lower(), role="admin")
        user.set_password(password)
        db.session.add(user)
        db.session.commit()
        click.echo(f"Admin created for {email}.")

    @app.cli.command("seed-demo")
    def seed_demo():
        admin = User.query.filter_by(email="admin@clinic.local").first()
        if not admin:
            admin = User(full_name="Clinic Admin", email="admin@clinic.local", role="admin")
            admin.set_password("Admin@12345")
            db.session.add(admin)
            db.session.commit()
        click.echo("Demo login: admin@clinic.local / Admin@12345")
        click.echo(f"Using database: {current_app.config['SQLALCHEMY_DATABASE_URI']}")
