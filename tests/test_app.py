from fastapi.testclient import TestClient

from src.app import activities, app


client = TestClient(app)


def test_unregister_participant_from_activity():
    # Arrange
    activity_name = "Chess Club"
    email = "test-student@mergington.edu"
    activity_participants = activities[activity_name]["participants"]

    if email in activity_participants:
        activity_participants.remove(email)

    # Act
    signup_response = client.post(
        f"/activities/{activity_name}/signup",
        params={"email": email},
    )

    # Assert
    assert signup_response.status_code == 200
    assert email in activities[activity_name]["participants"]

    # Act
    unsubscribe_response = client.delete(
        f"/activities/{activity_name}/participants/{email}"
    )

    # Assert
    assert unsubscribe_response.status_code == 200
    assert email not in activities[activity_name]["participants"]


def test_duplicate_signup_is_rejected():
    # Arrange
    activity_name = "Chess Club"
    email = "duplicate-student@mergington.edu"
    activity_participants = activities[activity_name]["participants"]

    if email in activity_participants:
        activity_participants.remove(email)

    # Act
    first_signup_response = client.post(
        f"/activities/{activity_name}/signup",
        params={"email": email},
    )
    second_signup_response = client.post(
        f"/activities/{activity_name}/signup",
        params={"email": email},
    )

    # Assert
    assert first_signup_response.status_code == 200
    assert second_signup_response.status_code == 400
    assert "already signed up" in second_signup_response.json()["detail"].lower()


def test_signup_is_rejected_when_activity_is_full():
    # Arrange
    activity_name = "Chess Club"
    email = "full-capacity@mergington.edu"
    activity = activities[activity_name]
    original_participants = list(activity["participants"])
    original_max_participants = activity["max_participants"]

    activity["participants"] = [
        f"student{i}@mergington.edu" for i in range(original_max_participants)
    ]

    try:
        # Act
        response = client.post(
            f"/activities/{activity_name}/signup",
            params={"email": email},
        )

        # Assert
        assert response.status_code == 400
        assert "full" in response.json()["detail"].lower()
    finally:
        activity["participants"] = original_participants
        activity["max_participants"] = original_max_participants
