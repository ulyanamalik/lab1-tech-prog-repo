import sys
from pathlib import Path

import pytest
from fastapi.testclient import TestClient

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from lab6.app import create_app
from lab3.characters import Achievement


@pytest.fixture
def client(tmp_path):
    with TestClient(create_app(tmp_path / "heroes.json")) as test_client:
        yield test_client


def test_read_created_hero(client):
    created = client.post(
        "/api/v1/heroes",
        json={"name": "Маг Артур", "heroClassCode": "mage"},
    )

    assert created.status_code == 201
    location = created.headers["Location"]
    assert location.startswith("/api/v1/heroes/%D0%9C")
    assert "%20" in location

    loaded = client.get(location)
    assert loaded.status_code == 200
    assert loaded.json() == created.json()
    assert loaded.json()["name"] == "Маг Артур"


def test_blank_name_returns_validation_error(client):
    response = client.post(
        "/api/v1/heroes",
        json={"name": " ", "heroClassCode": "mage"},
    )

    assert response.status_code == 400
    assert response.json()["code"] == "VALIDATION_ERROR"
    assert response.json()["fields"][0]["field"] == "name"


def test_invalid_index_keeps_purchased_item(client):
    created = client.post(
        "/api/v1/heroes",
        json={"name": "Merlin", "heroClassCode": "mage"},
    )
    location = created.headers["Location"]
    bought = client.post(f"{location}/purchases", json={"itemCode": "chainmail"})
    assert bought.status_code == 200

    sale = client.post(f"{location}/sales", json={"inventoryIndex": 1})
    hero = client.get(location)

    assert sale.status_code == 400
    assert sale.json()["code"] == "INVALID_INVENTORY_INDEX"
    assert hero.status_code == 200
    assert hero.json() == bought.json()["hero"]
    assert hero.json()["inventory"][0]["item"]["code"] == "chainmail"


def test_expedition_returns_report_and_adds_journal_entry(client):
    created = client.post(
        "/api/v1/heroes", json={"name": "Ульяна", "heroClassCode": "mage"}
    )
    location = created.headers["Location"]

    response = client.post(
        f"{location}/expeditions",
        json={"locationCode": "forest", "tacticCode": "balanced"},
    )

    assert response.status_code == 200, response.text
    result = response.json()
    assert result["expedition"]["locationCode"] == "forest"
    assert result["expedition"]["tacticCode"] == "balanced"
    assert result["expedition"]["battle"]["outcome"] in {"victory", "defeat"}
    assert result["hero"]["name"] == "Ульяна"

    journal = client.get(f"{location}/expeditions")
    assert journal.status_code == 200
    assert len(journal.json()) == 1


def test_hero_response_includes_achievement_description(client):
    client.post("/api/v1/heroes", json={"name": "Merlin", "heroClassCode": "mage"})
    hero = client.app.state.game.game.get_hero("Merlin")
    hero.unlock(Achievement.FIRST_BLOOD)

    response = client.get("/api/v1/heroes/Merlin")

    assert response.status_code == 200
    assert response.json()["achievements"] == [
        {
            "code": "first-blood",
            "name": "Первая кровь",
            "description": "Одержите первую победу в экспедиции.",
        }
    ]


def test_unknown_codes_return_client_error(client):
    client.post("/api/v1/heroes", json={"name": "Merlin", "heroClassCode": "mage"})

    unknown_item = client.post(
        "/api/v1/heroes/Merlin/purchases", json={"itemCode": "not-an-item"}
    )
    unknown_location = client.post(
        "/api/v1/heroes/Merlin/expeditions",
        json={"locationCode": "not-a-location", "tacticCode": "balanced"},
    )
    unknown_tactic = client.post(
        "/api/v1/heroes/Merlin/expeditions",
        json={"locationCode": "forest", "tacticCode": "not-a-tactic"},
    )

    for response in (unknown_item, unknown_location, unknown_tactic):
        assert response.status_code == 400
        assert response.json()["code"] == "UNKNOWN_CODE"


def test_shop_and_ranger_response_serialize_bow(client):
    shop = client.get("/api/v1/shop/items")
    assert shop.status_code == 200
    elven_bow = next(item for item in shop.json() if item["code"] == "elven-bow")
    assert elven_bow["criticalChance"] == pytest.approx(0.4)

    ranger = client.post(
        "/api/v1/heroes", json={"name": "Рейнджер", "heroClassCode": "ranger"}
    )
    assert ranger.status_code == 201
    loaded = client.get(ranger.headers["Location"])
    assert loaded.status_code == 200
    assert loaded.json()["weapon"]["criticalChance"] == pytest.approx(0.3)


def test_insufficient_gold_returns_conflict(client):
    created = client.post(
        "/api/v1/heroes", json={"name": "Маг", "heroClassCode": "mage"}
    )

    response = client.post(
        f"{created.headers['Location']}/purchases", json={"itemCode": "iron-sword"}
    )

    assert response.status_code == 409
    assert response.json()["code"] == "INSUFFICIENT_GOLD"


if __name__ == "__main__":
    import pytest

    raise SystemExit(pytest.main(["-q", __file__]))
