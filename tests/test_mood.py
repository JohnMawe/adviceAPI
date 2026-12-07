import pytest

# Global function
base_url = "/advice"
mood_url = "/mood"
mood = "Procrastination"
slug = "Lazy"
sample_id = 1
mood_payload = {
    "mood": mood,
    "slug": slug
}

bad_first_payload = {
    "mod": mood,
    "slug": slug
}

bad_second_payload = {
    "mood": mood,
    "slg": slug
}

empty_mood = {
    "mood": " ",
    "slug": slug
}

mood_int = {
    "mood": 123,
    "slug": slug
}

slug_int = {
    "mood": mood,
    "slug": 123
}

new_payload = {
    "mood": "Lazy",
    "slug": "Procrastination"
}

json_payload = {
    "advice": "Test before push to production",
    "author_id": sample_id
}

invalid_payload_key = [
    pytest.param(
        {},
        id="empty_json"
    ),
    pytest.param(
        bad_first_payload,
        id="bad_first_payload"
    ),
    pytest.param(
        bad_second_payload,
        id="bad_second_payload"
    )
]


invalid_payload_value = [
    pytest.param(
        empty_mood,
        "Mood name cannot be empty",
        id="empty_mood"
    ),
    pytest.param(
        slug_int,
        "Slug name must be a string",
        id="slug_int"
    ),
    pytest.param(
        mood_int,
        "Mood name must be a string",
        id="mood_int"
    )
]

# Helper function

def create_new_mood(client, json=mood_payload, code=201):
    response = client.post(mood_url, json=json)
    assert response.status_code == code
    return response

#---------------------TESTING----------------------

def test_get_empty_mood(client):
    response = client.get(mood_url)

    assert response.status_code == 200
    data = response.get_json()
    assert data["data"] is None
    assert data["message"] == "No available mood"
    assert data["success"] is True

def test_get_moods(client):
    create_new_mood(client)

    response = client.get(mood_url)
    assert response.status_code == 200
    data = response.get_json()
    assert len(data["data"]) == 1
    assert data["success"] is True
    assert data["data"][0]["mood"] == mood

def test_get_mood(client):
    new_author = create_new_mood(client)
    mood_id = new_author.get_json()["data"]["mood_id"]

    response = client.get(
        f"{mood_url}/{mood_id}"
    )
    assert response.status_code == 200
    data = response.get_json()
    assert data["success"] is True
    assert data["message"] == "Mood retrieved successfully"
    assert isinstance(data["data"]["mood_id"], int)
    assert data["data"]["slug"] == slug

def test_mood_not_found(client):
    response = client.get(
        f"{mood_url}/{sample_id}"
    )

    assert response.status_code == 404
    data = response.get_json()
    assert data["success"] is False
    assert data["error"] == "Mood ID not found"

def test_create_new_mood(client):
    response = create_new_mood(client)

    data = response.get_json()
    assert data["success"] is True
    assert data["message"] == "Mood saved successfully"
    assert isinstance(data["data"]["mood_id"], int)

def test_no_json(client):
    response = client.post(mood_url)

    assert response.status_code == 400
    data = response.get_json()
    assert data["success"] is False
    assert data["error"] == "Request body must be JSON"

@pytest.mark.parametrize(
    "payload",
    invalid_payload_key
)
def test_create_key_validation(client, payload):
    response = create_new_mood(
        client, json=payload, code=200
    )

    data = response.get_json()
    assert data["success"] is False
    assert data["error"] == "'mood' and 'slug' field are required"

@pytest.mark.parametrize(
    "payload, error_message",
    invalid_payload_value
)
def test_create_value_validation(client, payload, error_message):
    response = create_new_mood(
        client, json=payload, code=400
    )
    data = response.get_json()
    assert data["success"] is False
    assert data["error"] == error_message

def test_update_mood(client):
    new_mood = create_new_mood(client)
    mood_id = new_mood.get_json()["data"]["mood_id"]

    response = client.put(
        f"{mood_url}/{mood_id}", json=new_payload
    )

    assert response.status_code == 200
    data = response.get_json()
    assert data["success"] is True
    assert data["message"] == "Mood updated successfully"

@pytest.mark.parametrize(
    "payload",
    invalid_payload_key
)
def test_update_key_validation(client, payload):
    new_mood = create_new_mood(client)
    mood_id = new_mood.get_json()["data"]["mood_id"]

    response = client.put(
        f"{mood_url}/{mood_id}",
        json=payload
    )

    assert response.status_code == 200
    data = response.get_json()
    assert data["success"] is False
    assert data["error"] == "'mood' and 'slug' field are required"

@pytest.mark.parametrize(
    "payload, error_message",
    invalid_payload_value
)
def test_update_value_validation(client, payload, error_message):
    new_mood = create_new_mood(client)
    mood_id = new_mood.get_json()["data"]["mood_id"]

    response = client.put(
        f"{mood_url}/{mood_id}",
        json=payload
    )

    assert response.status_code == 400
    data = response.get_json()
    assert data["success"] is False
    assert data["error"] == error_message

def test_update_not_found(client):
    response = client.put(
        f"{mood_url}/{sample_id}", json=new_payload
    )

    assert response.status_code == 404
    data = response.get_json()
    assert data["success"] is False
    assert data["error"] == "Mood ID not found"


def test_delete_author(client):
    response = create_new_mood(client)
    mood_id = response.get_json()["data"]["mood_id"]
    response = client.delete(f"{mood_url}/{mood_id}")

    assert response.status_code == 204

    response = client.get(f"{mood_url}/{mood_id}")
    assert response.status_code == 404

def test_delete_not_found(client):
    response = client.delete(f"{mood_url}/{sample_id}")

    assert response.status_code == 404

    data = response.get_json()
    assert data["success"] is False
    assert data["error"] == "Mood ID not found"
