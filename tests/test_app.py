import sys
from pathlib import Path

import pytest
from fastapi.testclient import TestClient

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "src"))

from app import app  # noqa: E402

client = TestClient(app)


def test_get_activities_returns_all_activities():
    response = client.get("/activities")
    assert response.status_code == 200
    activities = response.json()
    assert "Chess Club" in activities
    assert "Programming Class" in activities
    assert "Gym Class" in activities


def test_new_activities_exist():
    response = client.get("/activities")
    activities = response.json()
    for name in ["Soccer Team", "Basketball Team", "Art Club", "Drama Club", "Science Club", "Math Club"]:
        assert name in activities
        assert "description" in activities[name]
        assert "schedule" in activities[name]
        assert "max_participants" in activities[name]
        assert "participants" in activities[name]


def test_signup_for_activity_success():
    email = "newstudent@mergington.edu"
    response = client.post(f"/activities/Chess Club/signup?email={email}")
    assert response.status_code == 200
    assert email in response.json()["message"]
    activities = client.get("/activities").json()
    assert email in activities["Chess Club"]["participants"]
    # Clean up
    client.delete(f"/activities/Chess Club/signup?email={email}")


def test_signup_duplicate_is_rejected():
    email = "duplicate@mergington.edu"
    first = client.post(f"/activities/Science Club/signup?email={email}")
    assert first.status_code == 200
    second = client.post(f"/activities/Science Club/signup?email={email}")
    assert second.status_code == 400
    # Clean up
    client.delete(f"/activities/Science Club/signup?email={email}")


def test_signup_unknown_activity_returns_404():
    response = client.post("/activities/Unknown Club/signup?email=someone@mergington.edu")
    assert response.status_code == 404


def test_unregister_from_activity_success():
    email = "leaving@mergington.edu"
    client.post(f"/activities/Math Club/signup?email={email}")
    response = client.delete(f"/activities/Math Club/signup?email={email}")
    assert response.status_code == 200
    activities = client.get("/activities").json()
    assert email not in activities["Math Club"]["participants"]


def test_unregister_not_signed_up_returns_404():
    response = client.delete("/activities/Math Club/signup?email=nothere@mergington.edu")
    assert response.status_code == 404


def test_unregister_unknown_activity_returns_404():
    response = client.delete("/activities/Unknown Club/signup?email=someone@mergington.edu")
    assert response.status_code == 404
