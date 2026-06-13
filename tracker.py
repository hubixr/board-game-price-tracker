#!/usr/bin/env python3
"""
Board Game Price Tracker
Sledzi ceny gier planszowych zdefiniowanych w config.yaml.
Scrapuje Ceneo.pl i Allegro.pl, zapisuje historie do CSV.
"""
import csv
import os
import sys
from datetime import datetime
from pathlib import Path

import yaml
from rich.console import Console
from rich.table import Table
from rich.live import Live
from rich import print as rprint

from scraper import scrape_ceneo, scrape_allegro

console = Console()

# Sciezka do katalogu projektu
PROJECT_DIR = Path(__file__).resolve().parent
CONFIG_PATH = PROJECT_DIR / "config.yaml"


def load_config(path: Path = CONFIG_PATH) -> dict:
    """Laduje konfiguracje z pliku YAML."""
    if not path.exists():
        console.print(f"[red]Plik konfiguracyjny nie istnieje: {path}[/red]")
        sys.exit(1)
    with open(path, "r", encoding="utf-8") as f:
        return yaml.safe_load(f)


def save_to_csv(results: list, output_path: str):
    """Zapisuje wyniki do pliku CSV (dopisywanie)."""
    file_exists = os.path.isfile(output_path)
    os.makedirs(os.path.dirname(output_path), exist_ok=True)

    with open(output_path, "a", newline="", encoding="utf-8") as f:
        writer = csv.writer(f)
        if not file_exists:
            writer.writerow(["timestamp", "game", "store", "price", "currency", "url"])
        for r in results:
            if r:
                writer.writerow([
                    datetime.now().isoformat(),
                    r["name"],
                    r["store"],
                    r["price"],
                    r.get("currency", "PLN"),
                    r["url"],
                ])


def check_price_drop(game_name: str, new_price: float, output_path: str, threshold_pct: float):
    """Sprawdza, czy cena spadla wzgledem ostatniego odczytu."""
    if not os.path.isfile(output_path):
        return
    previous_prices = []
    with open(output_path, "r", encoding="utf-8") as f:
        reader = csv.DictReader(f)
        for row in reader:
            if row["game"] == game_name:
                previous_prices.append(float(row["price"]))
    if previous_prices:
        old_price = previous_prices[-1]
        drop_pct = ((old_price - new_price) / old_price) * 100
        if drop_pct >= threshold_pct:
            console.print(
                f"  [yellow]🔔 SPADEK CENY: {game_name} [/yellow]"
                f"[green]{old_price:.2f} → {new_price:.2f} zł (-{drop_pct:.1f}%)[/green]"
            )


def run_check():
    """Glowna petla: pobiera konfiguracje, scrapuje, wyswietla wyniki."""
    config = load_config()
    games = config.get("games", [])
    settings = config.get("settings", {})
    output_file = str(PROJECT_DIR / settings.get("output_file", "data/prices.csv"))
    threshold = settings.get("price_drop_threshold_percent", 10)

    if not games:
        console.print("[yellow]Brak gier w konfiguracji. Dodaj gry do config.yaml[/yellow]")
        return

    console.print(f"\n[bold cyan]🎲 Board Game Price Tracker[/bold cyan]")
    console.print(f"[dim]{datetime.now().strftime('%Y-%m-%d %H:%M:%S')}[/dim]\n")

    table = Table(title="Wyniki", header_style="bold white")
    table.add_column("Gra", style="cyan", no_wrap=True)
    table.add_column("Sklep", style="magenta")
    table.add_column("Cena", style="green", justify="right")
    table.add_column("Link", style="dim")

    results = []

    for game in games:
        name = game["name"]
        ceneo_url = game.get("ceneo_url", "")
        allegro_url = game.get("allegro_url", "")

        console.print(f"[bold]{name}[/bold]")

        # Ceneo
        ceneo_result = scrape_ceneo(name, ceneo_url)
        if ceneo_result:
            results.append(ceneo_result)
            check_price_drop(name, ceneo_result["price"], output_file, threshold)
            table.add_row(
                ceneo_result["name"][:40],
                "Ceneo",
                f"{ceneo_result['price']:.2f} PLN",
                ceneo_result["url"][:60],
            )
        else:
            console.print("  [red]Ceneo: brak wyniku[/red]")

        # Allegro
        allegro_result = scrape_allegro(name, allegro_url)
        if allegro_result:
            results.append(allegro_result)
            check_price_drop(name, allegro_result["price"], output_file, threshold)
            table.add_row(
                allegro_result["name"][:40],
                "Allegro",
                f"{allegro_result['price']:.2f} PLN",
                allegro_result["url"][:60],
            )
        else:
            console.print("  [red]Allegro: brak wyniku[/red]")

    if results:
        console.print(table)
        save_to_csv(results, output_file)
        console.print(f"\n[dim]Zapisano {len(results)} wynikow do {output_file}[/dim]")
    else:
        console.print("[red]Nie udalo sie pobrac zadnych cen.[/red]")


if __name__ == "__main__":
    run_check()
