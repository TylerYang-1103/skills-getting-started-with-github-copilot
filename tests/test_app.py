from fastapi.testclient import TestClient

from src.app import activities, app


client = TestClient(app)


def test_unregister_participant_from_activity():
    activity_name = "Chess Club"
    email = "test-student@mergington.edu"

    signup_response = client.post(
        f"/activities/{activity_name}/signup",
        params={"email": email},
    )
    assert signup_response.status_code == 200
    assert email in activities[activity_name]["participants"]

    unsubscribe_response = client.delete(
        f"/activities/{activity_name}/participants/{email}"
    )
    assert unsubscribe_response.status_code == 200
    assert email not in activities[activity_name]["participants"]
