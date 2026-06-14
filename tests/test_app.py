from app import create_app
from app.config import TestConfig
from app.extensions import db
from app.models import User


def test_health_endpoint():
    app = create_app(TestConfig)
    with app.app_context():
        db.create_all()
        user = User(full_name="Admin", email="admin@test.local", role="admin")
        user.set_password("password")
        db.session.add(user)
        db.session.commit()

    client = app.test_client()
    response = client.get("/api/v1/health")
    assert response.status_code == 200
    assert response.get_json()["status"] == "ok"
