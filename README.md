# 🎲 Board Game Price Tracker

Śledzi ceny gier planszowych na **Ceneo.pl** i **Allegro.pl**.
Projekt w Pythonie – scrapuje ceny, zapisuje historię do CSV i powiadamia o spadkach.

## Struktura projektu

```
.
├── config.yaml          # Lista gier + ustawienia
├── tracker.py           # Główny skrypt
├── scraper/
│   ├── __init__.py
│   ├── ceneo.py         # Scraper Ceneo.pl
│   └── allegro.py       # Scraper Allegro.pl
├── data/
│   └── prices.csv       # Historia cen (auto-generowane)
├── requirements.txt
└── README.md
```

## Instalacja

```bash
git clone https://github.com/YOUR_USER/board-game-price-tracker.git
cd board-game-price-tracker
pip install -r requirements.txt
```

## Konfiguracja

Edytuj `config.yaml` – dodaj swoje gry:

```yaml
games:
  - name: "Gloomhaven: Jaws of the Lion"
    ceneo_url: ""
    allegro_url: ""

  - name: "Terraformacja Marsa"
    ceneo_url: ""
    allegro_url: ""
```

Możesz też podać bezpośrednie URLe do konkretnych ofert zamiast wyszukiwania.

## Użycie

```bash
python tracker.py
```

Wynik zostanie wyświetlony w tabeli i zapisany do `data/prices.csv`.

## Automatyzacja (Windows Task Scheduler)

Aby uruchamiać co 6 godzin automatycznie:

1. Otwórz **Task Scheduler** (Harmonogram zadań)
2. Utwórz nowe zadanie
3. Trigger: codziennie, powtarzaj co 6 godzin
4. Action: `python E:\testy-odysseus\tracker.py`

## TODO

- [ ] Wsparcie dla więcej sklepów (Amazon, Empik, Planszeo)
- [ ] Powiadomienia e-mail / Telegram
- [ ] Dashboard webowy (Flask)
- [ ] Docker image
