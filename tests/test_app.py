import os
import tempfile
import pytest

from app import app, db, Task

@pytest.fixture()
def client():
    db_fd, db_path = tempfile.mkstemp()
    app.config["SQLALCHEMY_DATABASE_URI"] = "sqlite:///" + db_path
    app.config["TESTING"] = True
    with app.app_context():
        db.create_all()
    with app.test_client() as client:
        yield client
    os.close(db_fd)
    os.unlink(db_path)

def test_add_task_and_list(client):
    resp = client.post("/", data={"title": "Test task", "priority": "1"}, follow_redirects=True)
    assert resp.status_code == 200
    assert b"Task added!" in resp.data
    assert b"Test task" in resp.data

def test_toggle_and_delete(client):
    # add
    client.post("/", data={"title": "To toggle", "priority": "2"}, follow_redirects=True)
    with app.app_context():
        t = Task.query.filter_by(title="To toggle").first()
        tid = t.id
    # toggle
    resp = client.post(f"/toggle/{tid}", follow_redirects=True)
    assert resp.status_code == 200
    # delete
    resp = client.post(f"/delete/{tid}", follow_redirects=True)
    assert resp.status_code == 200
