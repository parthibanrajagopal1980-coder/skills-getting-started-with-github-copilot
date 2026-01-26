import pytest
from fastapi import HTTPException

def test_root_redirect(client):
    """Test that root endpoint redirects to static index.html"""
    # TestClient follows redirects by default, so we need to check if it serves the HTML
    response = client.get("/")
    assert response.status_code == 200
    # Check that we got the HTML content (redirect was followed)
    assert "Mergington High School Activities" in response.text
    assert "<!DOCTYPE html>" in response.text

def test_get_activities(client):
    """Test getting all activities"""
    response = client.get("/activities")
    assert response.status_code == 200

    data = response.json()
    assert isinstance(data, dict)
    assert len(data) > 0

    # Check that we have some expected activities
    assert "Debate Club" in data
    assert "Science Club" in data

    # Check structure of activity data
    debate_club = data["Debate Club"]
    assert "description" in debate_club
    assert "schedule" in debate_club
    assert "max_participants" in debate_club
    assert "participants" in debate_club
    assert isinstance(debate_club["participants"], list)

def test_signup_success(client):
    """Test successful signup for an activity"""
    # First, get initial participants
    response = client.get("/activities")
    initial_data = response.json()
    initial_participants = len(initial_data["Debate Club"]["participants"])

    # Sign up a new participant
    response = client.post("/activities/Debate%20Club/signup?email=newstudent@mergington.edu")
    assert response.status_code == 200

    data = response.json()
    assert "message" in data
    assert "newstudent@mergington.edu" in data["message"]
    assert "Debate Club" in data["message"]

    # Verify the participant was added
    response = client.get("/activities")
    updated_data = response.json()
    updated_participants = updated_data["Debate Club"]["participants"]
    assert len(updated_participants) == initial_participants + 1
    assert "newstudent@mergington.edu" in updated_participants

def test_signup_activity_not_found(client):
    """Test signup for non-existent activity"""
    response = client.post("/activities/NonExistent%20Activity/signup?email=test@mergington.edu")
    assert response.status_code == 404

    data = response.json()
    assert "detail" in data
    assert "Activity not found" in data["detail"]

def test_signup_already_registered(client):
    """Test signup when student is already registered"""
    # First sign up
    client.post("/activities/Debate%20Club/signup?email=duplicate@mergington.edu")

    # Try to sign up again
    response = client.post("/activities/Debate%20Club/signup?email=duplicate@mergington.edu")
    assert response.status_code == 400

    data = response.json()
    assert "detail" in data
    assert "already signed up" in data["detail"]

def test_unregister_success(client):
    """Test successful unregister from an activity"""
    # First sign up a participant
    client.post("/activities/Science%20Club/signup?email=removeme@mergington.edu")

    # Get initial count
    response = client.get("/activities")
    initial_data = response.json()
    initial_participants = len(initial_data["Science Club"]["participants"])

    # Unregister the participant
    response = client.delete("/activities/Science%20Club/unregister?email=removeme@mergington.edu")
    assert response.status_code == 200

    data = response.json()
    assert "message" in data
    assert "removeme@mergington.edu" in data["message"]
    assert "Science Club" in data["message"]

    # Verify the participant was removed
    response = client.get("/activities")
    updated_data = response.json()
    updated_participants = updated_data["Science Club"]["participants"]
    assert len(updated_participants) == initial_participants - 1
    assert "removeme@mergington.edu" not in updated_participants

def test_unregister_activity_not_found(client):
    """Test unregister from non-existent activity"""
    response = client.delete("/activities/NonExistent%20Activity/unregister?email=test@mergington.edu")
    assert response.status_code == 404

    data = response.json()
    assert "detail" in data
    assert "Activity not found" in data["detail"]

def test_unregister_not_registered(client):
    """Test unregister when student is not registered"""
    response = client.delete("/activities/Debate%20Club/unregister?email=notregistered@mergington.edu")
    assert response.status_code == 400

    data = response.json()
    assert "detail" in data
    assert "not signed up" in data["detail"]