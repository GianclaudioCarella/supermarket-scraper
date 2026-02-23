from scrapers import get_browser_context
from typing import Dict, Any
import asyncio


async def scrape_carrefour(query: str) -> Dict[str, Any]:
    """
    Scrapes Carrefour Spain for products matching the query.
    URL pattern: https://www.carrefour.es/supermercado/search?q={query}
    """
    playwright, browser, context = await get_browser_context()
    products = []

    try:
        page = await context.new_page()
        url = f"https://www.carrefour.es/supermercado/search?q={query}"
        await page.goto(url, wait_until="domcontentloaded", timeout=30000)

        # Accept cookies if dialog appears
        try:
            await page.click("#onetrust-accept-btn-handler", timeout=5000)
            await page.wait_for_timeout(1000)
        except Exception:
            pass

        # Wait for product cards to load
        await page.wait_for_selector(".product-card__info", timeout=15000)

        items = await page.query_selector_all(".product-card")

        for item in items[:10]:
            try:
                name_el = await item.query_selector(".product-card__title")
                price_el = await item.query_selector(".product-card__price")
                img_el = await item.query_selector("img")
                unit_el = await item.query_selector(".product-card__unit-price")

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
