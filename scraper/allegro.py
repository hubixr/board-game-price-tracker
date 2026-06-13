"""
Scraper dla serwisu Allegro.pl
Wyszukuje produkt po nazwie i zwraca najnizsza cene (kup teraz).
"""
import re
import json
import requests
from bs4 import BeautifulSoup
from typing import Optional

HEADERS = {
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
                  "(KHTML, like Gecko) Chrome/125.0.0.0 Safari/537.36",
    "Accept-Language": "pl-PL,pl;q=0.9,en;q=0.8",
}

ALLEGRO_SEARCH_URL = "https://allegro.pl/listing?string={}"


def scrape_allegro(game_name: str, direct_url: str = "") -> Optional[dict]:
    """
    Scrapuje cene produktu z Allegro (tylko oferty Kup Teraz).
    Zwraca dict: {"store": "Allegro", "name": ..., "price": float, "currency": "PLN", "url": str}
    lub None gdy nie znaleziono.
    """
    if direct_url:
        search_url = direct_url
    else:
        query = game_name.replace(" ", "%20")
        search_url = ALLEGRO_SEARCH_URL.format(query)

    try:
        resp = requests.get(search_url, headers=HEADERS, timeout=15)
        resp.raise_for_status()
    except requests.RequestException as e:
        print(f"  [Allegro] Blad HTTP dla '{game_name}': {e}")
        return None

    soup = BeautifulSoup(resp.text, "lxml")

    # Szukamy pierwszego artykulu produktu
    article = soup.select_one("article[data-analytics-view-custom-item-id]")
    if not article:
        article = soup.select_one("article")

    if not article:
        print(f"  [Allegro] Nie znaleziono wynikow dla '{game_name}'")
        return None

    # Nazwa
    name_el = article.select_one("h2")
    product_name = name_el.get_text(strip=True) if name_el else game_name

    # Link
    link_el = article.select_one("a[href*='/oferta/']")
    product_url = link_el["href"] if link_el and link_el.get("href") else search_url
    if product_url.startswith("/"):
        product_url = "https://allegro.pl" + product_url

    # Cena
    price_el = article.select_one("[class*='price']")
    if not price_el:
        # fallback: szukamy wzorca "X zł" w calym artykule
        text = article.get_text()
        match = re.search(r"(\d+[,\.\s]?\d{0,2})\s*zł", text)
        if match:
            price_text = match.group(1)
        else:
            print(f"  [Allegro] Brak ceny dla '{game_name}'")
            return None
    else:
        price_text = price_el.get_text(strip=True)

    price_clean = re.sub(r"[^\d,.]", "", price_text).replace(",", ".")
    if price_clean.count(".") > 1:
        parts = price_clean.split(".")
        price_clean = "".join(parts[:-1]) + "." + parts[-1]

    try:
        price = float(price_clean)
    except ValueError:
        print(f"  [Allegro] Nie mozna sparsowac ceny '{price_text}' -> '{price_clean}'")
        return None

    return {
        "store": "Allegro",
        "name": product_name,
        "price": price,
        "currency": "PLN",
        "url": product_url,
    }
