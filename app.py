"""API simulada dos endpoints consumidos pelo case ETL.

As respostas vêm dos mesmos JSONs sintéticos usados no modo file.
Esta aplicação não é uma API oficial do Mercado Livre.
"""

import json
from pathlib import Path
from typing import Any

from fastapi import FastAPI, HTTPException, Query

DATA_DIR = Path(__file__).resolve().parent / "data"

app = FastAPI(
    title="Mercado Livre ETL Mock API",
    version="1.0.0",
    description=(
        "API pública simulada para demonstrar integração HTTP no case ETL. "
        "As respostas são sintéticas e reproduzem os contratos dos JSONs locais."
    ),
)


def load_json(file_name: str) -> dict[str, Any]:
    """Lê um fixture JSON da pasta data."""
    path = DATA_DIR / file_name
    try:
        content = json.loads(path.read_text(encoding="utf-8-sig"))
    except FileNotFoundError as error:
        raise HTTPException(500, f"Fixture ausente: {file_name}") from error
    except json.JSONDecodeError as error:
        raise HTTPException(500, f"Fixture inválido: {file_name}") from error

    if not isinstance(content, dict):
        raise HTTPException(500, f"Estrutura inválida: {file_name}")
    return content


def get_responses(file_name: str) -> list[dict[str, Any]]:
    """Retorna a coleção de pares request/response do fixture."""
    responses = load_json(file_name).get("responses")
    if not isinstance(responses, list):
        raise HTTPException(500, f"Campo responses ausente: {file_name}")
    return [entry for entry in responses if isinstance(entry, dict)]


def first_response(file_name: str) -> Any:
    """Retorna response direta ou a primeira response registrada."""
    content = load_json(file_name)
    if "response" in content:
        return content["response"]

    responses = content.get("responses")
    if not isinstance(responses, list) or not responses:
        raise HTTPException(500, f"Resposta ausente: {file_name}")

    first = responses[0]
    if not isinstance(first, dict) or "response" not in first:
        raise HTTPException(500, f"Resposta inválida: {file_name}")
    return first["response"]


def matches_product(title: str, query: str) -> bool:
    """Relaciona o título ao modelo pesquisado sem misturar variantes."""
    title = title.lower()
    query = query.lower()

    if "s24 ultra" in query:
        return "s24 ultra" in title
    if "s24 plus" in query:
        return "s24 plus" in title
    if "s25" in query:
        return "s25" in title
    if "s24" in query:
        return (
            "s24" in title
            and "s24 plus" not in title
            and "s24 ultra" not in title
        )
    return query in title


@app.get("/", tags=["service"])
def service_info() -> dict[str, Any]:
    return {
        "service": "Mercado Livre ETL Mock API",
        "official_api": False,
        "synthetic_data": True,
        "docs": "/docs",
        "health": "/health",
    }


@app.get("/health", tags=["service"])
def health() -> dict[str, str]:
    return {"status": "ok"}


@app.get("/sites/{site_id}/search", tags=["mercado-livre"])
def search_items(
    site_id: str,
    q: str = Query(..., min_length=1),
    condition: str | None = None,
    limit: int = Query(50, ge=1, le=50),
    offset: int = Query(0, ge=0),
) -> dict[str, Any]:
    """Busca publicações do modelo solicitado e aplica paginação."""
    recorded = first_response("search.json")
    if not isinstance(recorded, dict):
        raise HTTPException(500, "Fixture search.json inválido")

    results = recorded.get("results", [])
    if not isinstance(results, list):
        raise HTTPException(500, "Campo results inválido em search.json")

    filtered = [
        item
        for item in results
        if isinstance(item, dict)
        and matches_product(item.get("title", ""), q)
    ]

    # O parâmetro condition é registrado, mas o filtro final permanece no
    # Transformer para demonstrar a regra de negócio condition=new.
    page = filtered[offset:offset + limit]
    return {
        "site_id": site_id,
        "query": q,
        "condition": condition,
        "paging": {
            "total": len(filtered),
            "limit": limit,
            "offset": offset,
        },
        "results": page,
    }


@app.get("/products/search", tags=["mercado-livre"])
def search_catalog_products(
    site_id: str,
    q: str = Query(..., min_length=1),
    status: str = "active",
    limit: int = Query(10, ge=1, le=50),
    offset: int = Query(0, ge=0),
) -> dict[str, Any]:
    """Reproduz o contrato de pesquisa no catálogo."""
    recorded = first_response("products_search.json")
    if not isinstance(recorded, dict):
        raise HTTPException(500, "Fixture products_search.json inválido")

    results = recorded.get("results", [])
    if not isinstance(results, list):
        raise HTTPException(500, "Campo results inválido em products_search.json")

    filtered = [
        item
        for item in results
        if isinstance(item, dict)
        and matches_product(item.get("name", ""), q)
        and item.get("status", status) == status
    ]
    page = filtered[offset:offset + limit]
    return {
        "site_id": site_id,
        "keywords": q,
        "status": status,
        "paging": {
            "total": len(filtered),
            "limit": limit,
            "offset": offset,
        },
        "results": page,
    }


@app.get("/items/bulk", tags=["mercado-livre"])
def get_items_bulk(
    ids: str = Query(..., min_length=1),
) -> list[dict[str, Any]]:
    """Retorna somente os itens solicitados, inclusive erros por item."""
    requested_ids = {
        item_id.strip()
        for item_id in ids.split(",")
        if item_id.strip()
    }
    recorded = first_response("items_bulk.json")
    if not isinstance(recorded, list):
        raise HTTPException(500, "Fixture items_bulk.json inválido")

    return [
        entry
        for entry in recorded
        if isinstance(entry, dict)
        and str(entry.get("id", "")) in requested_ids
    ]


@app.get("/currencies", tags=["mercado-livre"])
def get_currencies() -> list[dict[str, Any]]:
    """Retorna as moedas de referência do fixture."""
    recorded = first_response("currencies.json")
    if not isinstance(recorded, list):
        raise HTTPException(500, "Fixture currencies.json inválido")
    return recorded


@app.get("/currency_conversions/search", tags=["mercado-livre"])
def get_currency_conversion(
    source: str = Query(..., alias="from", min_length=3, max_length=3),
    target: str = Query(..., alias="to", min_length=3, max_length=3),
) -> dict[str, Any]:
    """Retorna a conversão compatível com as moedas solicitadas."""
    for entry in get_responses("currency_conversions.json"):
        request = entry.get("request", {})
        response = entry.get("response")
        if (
            isinstance(request, dict)
            and request.get("from") == source
            and request.get("to") == target
            and isinstance(response, dict)
        ):
            return response

    raise HTTPException(404, "Conversão não encontrada")
