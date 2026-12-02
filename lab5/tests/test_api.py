VALID = {"name": "Alina", "email": "alina@example.com", "age": 20}


def create_user(client, **overrides):
    payload = {**VALID, **overrides}
    return client.post("/users", json=payload)


# --- Обычные сценарии (CRUD) ---

def test_create_user_201(client):
    r = create_user(client)
    assert r.status_code == 201
    body = r.json()
    assert "id" in body
    assert body["email"] == "alina@example.com"


def test_list_users_200(client):
    create_user(client)
    r = client.get("/users")
    assert r.status_code == 200
    assert len(r.json()) == 1


def test_get_user_200(client):
    uid = create_user(client).json()["id"]
    r = client.get(f"/users/{uid}")
    assert r.status_code == 200
    assert r.json()["name"] == "Alina"


def test_update_user_200(client):
    uid = create_user(client).json()["id"]
    r = client.put(f"/users/{uid}", json={**VALID, "age": 21})
    assert r.status_code == 200
    assert r.json()["age"] == 21


def test_delete_user_204(client):
    uid = create_user(client).json()["id"]
    assert client.delete(f"/users/{uid}").status_code == 204
    assert client.get(f"/users/{uid}").status_code == 404


# --- Граничные сценарии ---

def test_age_boundary_0_ok(client):
    assert create_user(client, age=0).status_code == 201


def test_age_boundary_150_ok(client):
    assert create_user(client, age=150).status_code == 201


def test_age_151_rejected(client):
    assert create_user(client, age=151).status_code == 422


def test_name_one_char_ok(client):
    assert create_user(client, name="A").status_code == 201


# --- Ошибочные сценарии ---

def test_get_user_404(client):
    r = client.get("/users/999999")
    assert r.status_code == 404
    assert r.json()["error"]["message"] == "User not found"


def test_duplicate_email_409(client):
    create_user(client)
    r = create_user(client)  # тот же email
    assert r.status_code == 409


def test_empty_name_422(client):
    r = create_user(client, name="")
    assert r.status_code == 422
    assert r.json()["error"]["code"] == "validation_error"


def test_invalid_email_422(client):
    assert create_user(client, email="not-an-email").status_code == 422


def test_negative_age_422(client):
    assert create_user(client, age=-5).status_code == 422


def test_wrong_type_age_422(client):
    assert create_user(client, age="twenty").status_code == 422


def test_delete_missing_404(client):
    assert client.delete("/users/999999").status_code == 404
