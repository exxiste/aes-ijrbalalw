import pytest

async def get_auth_headers(client, username="student", password="secretpassword"):
    await client.post("/auth/register", json={"username": username, "password": password})
    res = await client.post("/auth/login", json={"username": username, "password": password})
    token = res.json()["access_token"]
    return {"Authorization": f"Bearer {token}"}

@pytest.mark.asyncio
async def test_create_session(client):
    headers = await get_auth_headers(client)
    response = await client.post("/chat/session", headers=headers)
    assert response.status_code == 201
    data = response.json()
    assert "id" in data
    assert data["id"] == 1

@pytest.mark.asyncio
async def test_send_message_and_save_both(client):
    headers = await get_auth_headers(client)
    session_res = await client.post("/chat/session", headers=headers)
    session_id = session_res.json()["id"]

    msg_res = await client.post(
        "/chat/message",
        json={"session_id": session_id, "text": "Сколько идет доставка?"},
        headers=headers,
    )
    assert msg_res.status_code == 200
    data = msg_res.json()
    assert data["user_message"]["sender"] == "user"
    assert data["bot_message"]["sender"] == "bot"
    assert "рабочих дней" in data["bot_message"]["text"]

@pytest.mark.asyncio
async def test_get_history_and_access_control(client):
    headers_user1 = await get_auth_headers(client, "user1", "pass1234")
    session_res = await client.post("/chat/session", headers=headers_user1)
    session_id = session_res.json()["id"]

    await client.post("/chat/message", json={"session_id": session_id, "text": "Привет"}, headers=headers_user1)

    hist_res = await client.get(f"/chat/history/{session_id}", headers=headers_user1)
    assert hist_res.status_code == 200
    assert len(hist_res.json()) == 2

    headers_user2 = await get_auth_headers(client, "user2", "pass1234")
    forbidden_res = await client.get(f"/chat/history/{session_id}", headers=headers_user2)
    assert forbidden_res.status_code == 403
