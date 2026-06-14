import pytest
import json
from unittest.mock import MagicMock, patch


# ── Fixtures ──────────────────────────────────────────────────────────────────

@pytest.fixture
def mock_db():
    """Mock do cliente Supabase para não precisar de conexão real nos testes."""
    mock = MagicMock()
    return mock


@pytest.fixture
def client(mock_db):
    """Flask test client com Supabase mockado."""
    with patch("app.get_db", return_value=mock_db):
        from app import app
        app.config["TESTING"] = True
        with app.test_client() as c:
            yield c, mock_db


# ── Helpers ───────────────────────────────────────────────────────────────────

def make_response(data):
    """Cria um objeto response fake do Supabase."""
    resp = MagicMock()
    resp.data = data
    return resp


SAMPLE_TASKS = [
    {"id": 1, "title": "Estudar Flask", "description": "", "completed": False},
    {"id": 2, "title": "Fazer PR", "description": "Abrir pull request", "completed": True},
]


# ── Testes: GET / ─────────────────────────────────────────────────────────────

def test_index(client):
    c, _ = client
    response = c.get("/")
    assert response.status_code == 200
    data = response.get_json()
    assert "message" in data


# ── Testes: GET /tasks ────────────────────────────────────────────────────────

def test_get_tasks_retorna_lista(client):
    c, mock_db = client
    (mock_db.table.return_value
     .select.return_value
     .order.return_value
     .execute.return_value) = make_response(SAMPLE_TASKS)

    response = c.get("/tasks")

    assert response.status_code == 200
    data = response.get_json()
    assert isinstance(data, list)
    assert len(data) == 2


def test_get_tasks_lista_vazia(client):
    c, mock_db = client
    (mock_db.table.return_value
     .select.return_value
     .order.return_value
     .execute.return_value) = make_response([])

    response = c.get("/tasks")
    assert response.status_code == 200
    assert response.get_json() == []


# ── Testes: POST /tasks ───────────────────────────────────────────────────────

def test_create_task_sucesso(client):
    c, mock_db = client
    nova_task = {"id": 3, "title": "Nova tarefa", "description": "", "completed": False}
    (mock_db.table.return_value
     .insert.return_value
     .execute.return_value) = make_response([nova_task])

    response = c.post(
        "/tasks",
        data=json.dumps({"title": "Nova tarefa"}),
        content_type="application/json",
    )

    assert response.status_code == 201
    data = response.get_json()
    assert data["title"] == "Nova tarefa"
    assert data["completed"] is False


def test_create_task_sem_titulo(client):
    c, _ = client
    response = c.post(
        "/tasks",
        data=json.dumps({"description": "sem título"}),
        content_type="application/json",
    )
    assert response.status_code == 400
    assert "error" in response.get_json()


def test_create_task_body_vazio(client):
    c, _ = client
    response = c.post("/tasks", data="{}", content_type="application/json")
    assert response.status_code == 400


# ── Testes: PUT /tasks/<id> ───────────────────────────────────────────────────

def test_update_task_concluida(client):
    c, mock_db = client
    task_atualizada = {"id": 1, "title": "Estudar Flask", "description": "", "completed": True}
    (mock_db.table.return_value
     .update.return_value
     .eq.return_value
     .execute.return_value) = make_response([task_atualizada])

    response = c.put(
        "/tasks/1",
        data=json.dumps({"completed": True}),
        content_type="application/json",
    )

    assert response.status_code == 200
    assert response.get_json()["completed"] is True


def test_update_task_nao_encontrada(client):
    c, mock_db = client
    (mock_db.table.return_value
     .update.return_value
     .eq.return_value
     .execute.return_value) = make_response([])

    response = c.put(
        "/tasks/999",
        data=json.dumps({"completed": True}),
        content_type="application/json",
    )
    assert response.status_code == 404


def test_update_task_sem_campos_validos(client):
    c, _ = client
    response = c.put(
        "/tasks/1",
        data=json.dumps({}),
        content_type="application/json",
    )
    assert response.status_code == 400


def test_update_task_body_json_invalido(client):
    c, _ = client
    response = c.put(
        "/tasks/1",
        data="null",
        content_type="application/json",
    )
    assert response.status_code == 400
    assert response.get_json()["error"] == "Body JSON inválido."


# ── Testes: DELETE /tasks/<id> ────────────────────────────────────────────────

def test_delete_task_sucesso(client):
    c, mock_db = client
    (mock_db.table.return_value
     .delete.return_value
     .eq.return_value
     .execute.return_value) = make_response([{"id": 1}])

    response = c.delete("/tasks/1")
    assert response.status_code == 200
    assert "message" in response.get_json()


def test_delete_task_nao_encontrada(client):
    c, mock_db = client
    (mock_db.table.return_value
     .delete.return_value
     .eq.return_value
     .execute.return_value) = make_response([])

    response = c.delete("/tasks/999")
    assert response.status_code == 404
