"""Tests for the HealthAI Assistant API (M11, M18)."""

import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent.parent))

import pytest
from httpx import AsyncClient, ASGITransport
from app.main import app


@pytest.fixture
def client():
    transport = ASGITransport(app=app)
    return AsyncClient(transport=transport, base_url="http://test")


@pytest.mark.asyncio
async def test_health_endpoint(client):
    """Test the health check endpoint."""
    response = await client.get("/health")
    assert response.status_code == 200
    data = response.json()
    assert data["status"] == "healthy"
    assert "app" in data


@pytest.mark.asyncio
async def test_root_endpoint(client):
    """Test the root endpoint."""
    response = await client.get("/")
    assert response.status_code == 200
    data = response.json()
    assert "app" in data
    assert "docs" in data


@pytest.mark.asyncio
async def test_chat_endpoint(client):
    """Test the chat endpoint with a health query."""
    response = await client.post(
        "/api/chat",
        json={
            "message": "What are the symptoms of the flu?",
            "user_id": "test_user",
            "session_id": "test_session"
        }
    )
    assert response.status_code == 200
    data = response.json()
    assert "response" in data
    assert "model_used" in data


@pytest.mark.asyncio
async def test_chat_empty_message(client):
    """Test that empty message is rejected."""
    response = await client.post(
        "/api/chat",
        json={
            "message": "",
            "user_id": "test_user",
            "session_id": "test_session"
        }
    )
    assert response.status_code == 422  # Validation error


@pytest.mark.asyncio
async def test_feedback_endpoint(client):
    """Test the feedback endpoint."""
    response = await client.post(
        "/api/feedback?user_id=test_user&session_id=test_session&rating=5"
    )
    assert response.status_code == 200
    data = response.json()
    assert data["status"] == "thank_you"


@pytest.mark.asyncio
async def test_metrics_endpoint(client):
    """Test the metrics endpoint."""
    response = await client.get("/api/metrics")
    assert response.status_code == 200
    data = response.json()
    assert "total_requests" in data


@pytest.mark.asyncio
async def test_patient_endpoint(client):
    """Test the patient info endpoint."""
    response = await client.get("/api/patient/patient_001")
    assert response.status_code == 200