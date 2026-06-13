"""
Scraper dla serwisu Ceneo.pl
Wyszukuje produkt po nazwie i zwraca najnizsze ceny.
"""
import re
import requests
from bs4 import BeautifulSoup
from typing import Optional

HEADERS = {
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
                  "(KHTML, like Gecko) Chrome/125.0.0.0 Safari/537.36",
    "Accept-Language": "pl-PL,pl;q=0.9,en;q=0.8",
}

CENEO_SEARCH_URL = "https://www.ceneo.pl/;szukaj-{}"


def scrape_ceneo(game_name: str, direct_url: str = "") -> Optional[dict]:
    """
    Scrapuje cene produktu z Ceneo.
    Zwraca dict: {"store": "Ceneo", "name": ..., "price": float, "currency": "PLN", "url": str}
    lub None gdy nie znaleziono.
    """
    if direct_url:
        search_url = direct_url
    else:
        query = game_name.replace(" ", "+")
        search_url = CENEO_SEARCH_URL.format(query)

    try:
        resp = requests.get(search_url, headers=HEADERS, timeout=15)
        resp.raise_for_status()
    except requests.RequestException as e:
        print(f"  [Ceneo] Blad HTTP dla '{game_name}': {e}")
        return None

    soup = BeautifulSoup(resp.text, "lxml")

    # Szukamy pierwszego wyniku - kafelka produktu
    product = soup.select_one('[data-product-id]')
    if not product:
        print(f"  [Ceneo] Nie znaleziono wynikow dla '{game_name}'")
        return None

    # Nazwa
    name_el = product.select_one(".cat-prod-row__name a")
    product_name = name_el.get_text(strip=True) if name_el else game_name

    # Link
    link_el = product.select_one("a.js_clickHash")
    product_url = "https://www.ceneo.pl" + link_el["href"] if link_el and link_el.get("href") else search_url

    # Cena
    price_el = product.select_one(".value")
    if not price_el:
        print(f"  [Ceneo] Brak ceny dla '{game_name}'")
        return None

    price_text = price_el.get_text(strip=True)
    price_clean = re.sub(r"[^\d,.]", "", price_text).replace(",", ".")
    try:
        price = float(price_clean)
    except ValueError:
        print(f"  [Ceneo] Nie mozna sparsowac ceny '{price_text}'")
        return None

    return {
        "store": "Ceneo",
        "name": product_name,
        "price": price,
        "currency": "PLN",
        "url": product_url,
    }
