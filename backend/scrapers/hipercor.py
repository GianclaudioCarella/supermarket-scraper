from scrapers import get_browser_context
from typing import Dict, Any


async def scrape_hipercor(query: str) -> Dict[str, Any]:
    """
    Scrapes Hipercor (El Corte Inglés) for products matching the query.
    URL pattern: https://www.hipercor.es/supermercado/search/?s={query}
    """
    playwright, browser, context = await get_browser_context()
    products = []

    try:
        page = await context.new_page()
        url = f"https://www.hipercor.es/supermercado/search/?s={query}"
        await page.goto(url, wait_until="domcontentloaded", timeout=30000)

        # Accept cookies
        try:
            await page.click("#onetrust-accept-btn-handler", timeout=5000)
            await page.wait_for_timeout(1000)
        except Exception:
            pass

        # Wait for product grid
        await page.wait_for_selector(".grid-product", timeout=15000)

        items = await page.query_selector_all(".grid-product")

        for item in items[:10]:
            try:
                name_el = await item.query_selector(".product-card__description")
                price_el = await item.query_selector(".price-component__amount")
                img_el = await item.query_selector("img.product-image")
                unit_el = await item.query_selector(".price-per-unit")

                name = await name_el.inner_text() if name_el else "N/A"
                price = await price_el.inner_text() if price_el else "N/A"
                img = await img_el.get_attribute("src") if img_el else None
                unit = await unit_el.inner_text() if unit_el else None

                products.append(
                    {
                        "name": name.strip(),
                        "price": price.strip(),
                        "unit_price": unit.strip() if unit else None,
                        "image": img,
                        "url": url,
                    }
                )
            except Exception:
                continue

    except Exception as e:
        return {"error": str(e), "products": []}
    finally:
        await browser.close()
        await playwright.stop()

    return {"products": products, "url": url}
