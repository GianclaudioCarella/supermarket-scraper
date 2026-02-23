from scrapers import get_browser_context
from typing import Dict, Any


async def scrape_glovo(query: str) -> Dict[str, Any]:
    """
    Scrapes Glovo supermarket search for products.
    Glovo is a heavy SPA — we navigate to a supermarket store page and search from there.
    NOTE: Glovo may require login or show different stores based on location.
    The store slug used here is for a common Barcelona supermarket on Glovo.
    You may need to update STORE_URL with a valid Glovo store URL for your address.
    """
    playwright, browser, context = await get_browser_context()
    products = []

    # Update this URL with a valid Glovo supermarket store for your Barcelona address
    STORE_URL = "https://glovoapp.com/es/es/barcelona/supermercados-barna/"

    try:
        page = await context.new_page()
        await page.goto(STORE_URL, wait_until="domcontentloaded", timeout=30000)

        # Accept cookies
        try:
            await page.click("[data-test-id='cookies-accept-button']", timeout=5000)
            await page.wait_for_timeout(1000)
        except Exception:
            pass

        # Try to find a search input within the store
        try:
            await page.click("[data-test-id='store-search-input']", timeout=8000)
            await page.type("[data-test-id='store-search-input']", query, delay=80)
            await page.wait_for_timeout(2000)
        except Exception:
            # fallback: try generic search input
            try:
                await page.click("input[type='search']", timeout=5000)
                await page.type("input[type='search']", query, delay=80)
                await page.wait_for_timeout(2000)
            except Exception:
                return {
                    "error": "Could not find search input. Update STORE_URL in glovo.py.",
                    "products": [],
                    "url": STORE_URL,
                }

        # Wait for results
        await page.wait_for_selector("[data-test-id='product-row']", timeout=12000)
        items = await page.query_selector_all("[data-test-id='product-row']")

        for item in items[:10]:
            try:
                name_el = await item.query_selector("[data-test-id='product-name']")
                price_el = await item.query_selector("[data-test-id='product-price']")
                img_el = await item.query_selector("img")

                name = await name_el.inner_text() if name_el else "N/A"
                price = await price_el.inner_text() if price_el else "N/A"
                img = await img_el.get_attribute("src") if img_el else None

                products.append(
                    {
                        "name": name.strip(),
                        "price": price.strip(),
                        "unit_price": None,
                        "image": img,
                        "url": STORE_URL,
                    }
                )
            except Exception:
                continue

    except Exception as e:
        return {"error": str(e), "products": [], "url": STORE_URL}
    finally:
        await browser.close()
        await playwright.stop()

    return {"products": products, "url": STORE_URL}
