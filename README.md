# Mercado Libre ETL Mock API

## Objetivo

API simulada para demostrar la integración HTTP del caso técnico ETL cuando no se dispone de credenciales válidas para todos los endpoints oficiales.

> Esta aplicación no es una API oficial de Mercado Libre. Todos los datos son sintéticos.

## Endpoints

```text
GET /
GET /health
GET /sites/{site_id}/search
GET /products/search
GET /items/bulk
GET /currencies
GET /currency_conversions/search
```

## Ejecución local

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
python -m pytest -q
python -m uvicorn app:app --reload
```

Swagger:

```text
http://127.0.0.1:8000/docs
```

## Datos

La carpeta `data/` contiene contratos sintéticos equivalentes a los utilizados por el ETL:

```text
search.json
products_search.json
items_bulk.json
currencies.json
currency_conversions.json
```

El dataset final permite producir 5.000 publicaciones nuevas, con errores por ítem, productos usados, múltiples vendedores, precios, garantías y logística variados.

## Integración con el ETL

En `config/endpoints.json` del ETL, `base_urls.mock` debe apuntar a la URL local o pública del servicio. En `settings.json`:

```json
"source": {
  "mode": "api",
  "origin": "mock",
  "data_directory": "data"
}
```

## Publicación

El repositorio incluye `render.yaml`. El servicio debe instalar `requirements.txt` y ejecutar:

```text
uvicorn app:app --host 0.0.0.0 --port $PORT
```

## Transparencia

La API mock demuestra conexión HTTP, parámetros, paginación, lotes, respuestas JSON y errores. No debe presentarse como acceso oficial ni como fuente de datos reales.
