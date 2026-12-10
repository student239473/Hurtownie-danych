# Scrapery

## Pliki

| Plik | Do czego służy |
| --- | --- |
| `.gitignore` | Pomija w Git m.in. środowisko `.venv` i pliki cache Pythona. |
| `.python-version` | Wskazuje Python 3.14 dla `uv`. |
| `README.md` | Ta instrukcja. |
| `pyproject.toml` | Wersja Pythona, zależność Scrapy i konfiguracja projektu. |
| `uv.lock` | Dokładne wersje zależności instalowane przez `uv sync`. |
| `requirements.txt` | Alternatywna lista zależności dla `pip`. |
| `scraper\scrapy.cfg` | Wskazuje Scrapy moduł z ustawieniami projektu. |
| `scraper\scraper\__init__.py` | Oznacza pakiet projektu Scrapy. |
| `scraper\scraper\settings.py` | Ustawia robots.txt, opóźnienie, liczbę równoległych żądań i kodowanie wyniku. |
| `scraper\scraper\spiders\__init__.py` | Oznacza pakiet, w którym Scrapy wyszukuje scrapery. |
| `scraper\scraper\spiders\books.py` | Pobiera dane z demonstracyjnego Books to Scrape. |
| `scraper\scraper\spiders\pap.py` | Scraper artykułów PAP. |
| `src\hurtownie_danych\__init__.py` | Punkt wejścia komendy `hurtownie-danych` z `pyproject.toml` (wypisuje tekst powitalny). |
| `books.jsonl` | Wynik scrapera Books to Scrape; jeden rekord JSON na linię. |
| `pap.jsonl` | Plik wynikowy scrapera PAP; może być pusty, jeśli PAP zwróci błąd. |

## Uruchamianie

W PowerShell, w katalogu repozytorium:

```powershell
cd D:\Hurtownie-danych
uv sync
cd scraper
```

Wszystkie książki (do końca katalogu lub do osiągnięcia limitu):

```powershell
uv run --project .. scrapy crawl books -O ..\books.jsonl
```

PAP:

```powershell
uv run --project .. scrapy crawl pap -O ..\pap.jsonl
```

Opcjonalnie komendę powitalną projektu uruchomisz z katalogu głównego:

```powershell
uv run hurtownie-danych
```

## Limity

Scraper książek ma domyślny limit wyniku **50 MiB**. Przed zapisaniem każdego
rekordu sprawdza jego rozmiar i kończy pracę, jeśli kolejny rekord przekroczyłby
limit. Używaj `-O`, które nadpisuje plik; `-o` dopisuje dane do istniejącego
pliku, więc jego wcześniejsza zawartość nie jest wliczana do limitu.

Zmień maksymalny rozmiar pliku na 10 MiB:

```powershell
uv run --project .. scrapy crawl books -a max_output_mib=10 -O ..\books.jsonl
```

Ogranicz liczbę stron katalogu do 5 (po 20 książek na stronę, maksymalnie około
100 rekordów):

```powershell
uv run --project .. scrapy crawl books -a max_pages=5 -O ..\books.jsonl
```

Możesz połączyć oba limity:

```powershell
uv run --project .. scrapy crawl books -a max_pages=5 -a max_output_mib=10 -O ..\books.jsonl
```

`max_output_mib` i `max_pages` muszą być dodatnimi liczbami całkowitymi. Tempo
pobierania jest domyślnie ograniczone do jednego żądania na domenę naraz i
jednosekundowej przerwy. Zwiększ przerwę dla wolniejszego, łagodniejszego
pobierania, np.:

```powershell
uv run --project .. scrapy crawl books -s DOWNLOAD_DELAY=2 -O ..\books.jsonl
```
