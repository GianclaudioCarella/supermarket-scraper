from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse
import asyncio
import os

from scrapers.carrefour import scrape_carrefour
from scrapers.hipercor import scrape_hipercor
from scrapers.glovo import scrape_glovo

app = FastAPI(title="Supermarket Price Comparator")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

frontend_path = os.path.join(os.path.dirname(__file__), "..", "frontend")
app.mount("/static", StaticFiles(directory=frontend_path), name="static")


@app.get("/")
async def root():
    return FileResponse(os.path.join(frontend_path, "index.html"))


@app.get("/api/search")
async def search(q: str):
    """Search for a product across all supermarkets in parallel."""
    results = await asyncio.gather(
        scrape_carrefour(q),
        scrape_hipercor(q),
        scrape_glovo(q),
        return_exceptions=True,
    )

    supermarkets = ["carrefour", "hipercor", "glovo"]
    response = {}

    for i, supermarket in enumerate(supermarkets):
        result = results[i]
        if isinstance(result, Exception):
            response[supermarket] = {"error": str(result), "products": []}
        else:
            response[supermarket] = result

    return response
