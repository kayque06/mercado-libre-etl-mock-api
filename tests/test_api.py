"""Testes dos endpoints da API mock."""

from fastapi.testclient import TestClient

from app import app


client = TestClient(app)


def test_health():
    response = client.get(
        "/health"
    )

    assert response.status_code == 200
    assert response.json() == {
        "status": "ok"
    }


def test_search_filters_s24_and_paginates():
    response = client.get(
        "/sites/MLA/search",
        params={
            "q": "Samsung Galaxy S24",
            "condition": "new",
            "limit": 50,
            "offset": 0,
        },
    )

    body = response.json()

    assert response.status_code == 200
    assert body["paging"] == {
        "total": 130,
        "limit": 50,
        "offset": 0,
    }

    assert len(body["results"]) == 50

    assert all(
        "Samsung Galaxy S24 "
        in item["title"]
        and "S24 Plus"
        not in item["title"]
        and "S24 Ultra"
        not in item["title"]
        for item in body["results"]
    )


def test_search_returns_second_page():
    response = client.get(
        "/sites/MLA/search",
        params={
            "q": "Samsung Galaxy S24",
            "condition": "new",
            "limit": 50,
            "offset": 50,
        },
    )

    body = response.json()

    assert response.status_code == 200
    assert body["paging"]["total"] == 130
    assert body["paging"]["offset"] == 50
    assert len(body["results"]) == 50


def test_search_filters_each_model():
    expected_models = {
        "Samsung Galaxy S24": (
            "Samsung Galaxy S24 "
        ),
        "Samsung Galaxy S24 Plus": (
            "Samsung Galaxy S24 Plus"
        ),
        "Samsung Galaxy S24 Ultra": (
            "Samsung Galaxy S24 Ultra"
        ),
        "Samsung Galaxy S25": (
            "Samsung Galaxy S25"
        ),
    }

    for query, expected_title in (
        expected_models.items()
    ):
        response = client.get(
            "/sites/MLA/search",
            params={
                "q": query,
                "limit": 50,
                "offset": 0,
            },
        )

        assert response.status_code == 200

        results = response.json()[
            "results"
        ]

        assert results

        assert all(
            expected_title
            in item["title"]
            for item in results
        )


def test_catalog_search_filters_model():
    response = client.get(
        "/products/search",
        params={
            "site_id": "MLA",
            "q": (
                "Samsung Galaxy "
                "S24 Ultra"
            ),
            "status": "active",
            "limit": 10,
            "offset": 0,
        },
    )

    body = response.json()

    assert response.status_code == 200
    assert body["paging"]["total"] == 1
    assert len(body["results"]) == 1

    assert (
        body["results"][0]["id"]
        == "MLA-CATALOG-S24ULTRA-DEMO"
    )


def test_items_bulk_filters_requested_ids():
    response = client.get(
        "/items/bulk",
        params={
            "ids": (
                "MLA-DEMO-001,"
                "MLA-DEMO-002"
            )
        },
    )

    body = response.json()

    assert response.status_code == 200

    assert [
        entry["id"]
        for entry in body
    ] == [
        "MLA-DEMO-001",
        "MLA-DEMO-002",
    ]

    assert all(
        entry["status_code"] == 200
        for entry in body
    )


def test_items_bulk_preserves_item_404():
    response = client.get(
        "/items/bulk",
        params={
            "ids": (
                "MLA-DEMO-001,"
                "MLA-DEMO-052"
            )
        },
    )

    body = response.json()

    assert response.status_code == 200

    assert [
        entry["id"]
        for entry in body
    ] == [
        "MLA-DEMO-001",
        "MLA-DEMO-052",
    ]

    assert body[0][
        "status_code"
    ] == 200

    assert body[1][
        "status_code"
    ] == 404


def test_currencies_matches_fixture():
    response = client.get(
        "/currencies"
    )

    assert response.status_code == 200

    assert [
        currency["id"]
        for currency in response.json()
    ] == [
        "ARS",
        "USD",
    ]


def test_ars_to_usd_conversion():
    response = client.get(
        "/currency_conversions/search",
        params={
            "from": "ARS",
            "to": "USD",
        },
    )

    assert response.status_code == 200

    body = response.json()

    assert body["currency_base"] == "ARS"
    assert body["currency_quote"] == "USD"
    assert body["rate"] == 0.001


def test_usd_to_ars_conversion():
    response = client.get(
        "/currency_conversions/search",
        params={
            "from": "USD",
            "to": "ARS",
        },
    )

    assert response.status_code == 200

    body = response.json()

    assert body["currency_base"] == "USD"
    assert body["currency_quote"] == "ARS"
    assert body["rate"] == 1000


def test_unknown_conversion_returns_404():
    response = client.get(
        "/currency_conversions/search",
        params={
            "from": "BRL",
            "to": "EUR",
        },
    )

    assert response.status_code == 404

    assert response.json() == {
        "detail": (
            "Conversão não encontrada"
        )
    }