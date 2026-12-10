import pytest
import allure
import json


def attach_json(data: object, name: str) -> None:
    allure.attach(
        json.dumps(data, ensure_ascii=False, indent=2),
        name=name,
        attachment_type=allure.attachment_type.JSON,
    )

@allure.feature("Tasks API")
def test_docs_avaliable(client):
    response = client.get("/docs")
    assert response.status_code == 200

def test_items(client):
    response = client.get("/tasks")
    assert response.status_code == 200
    assert isinstance(response.json(), list)

def test_create_task(client):
    new_task = {
        "title": "Купить молоко",
        "description": "2 литра"
    }
    response = client.post("/tasks", json=new_task)
    assert response.status_code == 201
    data = response.json()
    attach_json(data, "create_task_response")
    assert data["title"] == "Купить молоко"
    assert data["description"] == "2 литра"
    assert "id" in data


def test_create_task_without_title(client):
    response = client.post("/tasks", json={"description": "Без названия"})
    assert response.status_code == 422

def test_get_completed_tasks(client):
    response = client.get("/tasks?done=true")
    assert response.status_code == 200
    assert isinstance(response.json(), list)
    for task in response.json():
        assert task["done"] is True

def test_get_task(client, created_task):
    task_id = created_task["id"]
    response = client.get(f"/tasks/{task_id}")
    assert response.status_code == 200
    assert response.json()["title"] == created_task["title"]

def test_update_task(client, created_task):
    task_id = created_task["id"]
    patch_response = client.patch(f"/tasks/{task_id}", json={"done": True})
    assert patch_response.status_code == 200
    response = client.get(f"/tasks/{task_id}")
    assert response.status_code == 200
    assert response.json()["done"] is True

def test_get_nonexistent_task(client):
    response = client.get("/tasks/99999")
    assert response.status_code == 404

def test_delete_nonexistent_task(client):
    response = client.delete("/tasks/99999")
    assert response.status_code == 404

def test_delete_task(client, created_task):
    task_id = created_task["id"]
    delete_response = client.delete(f"/tasks/{task_id}")
    assert delete_response.status_code == 204
    response = client.get(f"/tasks/{task_id}")
    assert response.status_code == 404

@pytest.mark.parametrize("title", ["abc", "сходить покурить", "C" * 50],
                         ids=["short", "regular", "max_len"])
def test_valid_title(client, title):
    response = client.post("/tasks", json={"title": title})
    assert response.status_code == 201
    assert response.json()["title"] == title

@pytest.mark.parametrize("title", ["", " ", "  ", "a" * 51, "z" * 100],
                        ids=["empty", "single_space", "two_spaces", "over_limit", "too_long"])
def test_invalid_title(client, title):
    response = client.post("/tasks", json={"title": title})
    assert response.status_code == 422

@allure.story("Change task status")
@allure.title("Обновление статуса задачи на done={done}")
@pytest.mark.parametrize("done", [False, True], ids=["done_false", "done_true"])
def test_change_status(client, created_task, done):
    task_id = created_task["id"]
    with allure.step("Отправляем PATCH-запрос на обновление статуса"):
        response = client.patch(f"/tasks/{task_id}", json={"done": done})
        assert response.status_code == 200
        assert response.json()["done"] is done

    with allure.step("Проверяем сохранение статуса через GET"):
        get_response = client.get(f"/tasks/{task_id}")
        assert get_response.status_code == 200
        assert get_response.json()["done"] is done

def test_change_invalid_status(client, created_task):
    task_id = created_task["id"]
    response = client.patch(f"/tasks/{task_id}", json={"done": None})
    assert response.status_code == 422

def test_nonexistent_task_change_status(client):
    response = client.patch("/tasks/99999", json={"done": True})
    assert response.status_code == 404





