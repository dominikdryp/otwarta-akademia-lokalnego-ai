# Otwarta Akademia Lokalnego AI
[![Tests](https://github.com/dominikdryp/otwarta-akademia-lokalnego-ai/actions/workflows/tests.yml/badge.svg)](https://github.com/dominikdryp/otwarta-akademia-lokalnego-ai/actions/workflows/tests.yml)

Zbieram tu proste narzędzia, notatki i szablony dla osób nietechnicznych (głównie studentów innych kierunków i małych organizacji), które chcą odpalić darmowy model AI lokalnie na swoim komputerze. Bez abonamentów, bez wysyłania prywatnych notatek czy dokumentów do chmury i bez pisania kodu.

Pomysł wziął się z tego, że na praktykach w urzędzie i zakładzie karnym widziałem, jak pilnuje się prywatności danych, a na studiach (Sztuczna Inteligencja na PP) znajomi z innych kierunków często pytają, czy da się korzystać z AI za darmo i offline.

## Co jest w repo na ten moment

- `check_hardware.py` - prosty skrypt w Pythonie (bez zewnętrznych bibliotek, sama biblioteka standardowa), który sprawdza RAM, liczbę rdzeni CPU i VRAM (jeśli jest NVIDIA) i podpowiada, jaki model GGUF pójdzie płynnie.
- `tests/test_check_hardware.py` - testy jednostkowe (`unittest`) dla 4 klas sprzętu.
- `szablony/` - krótkie, sprawdzone prompty pod mniejsze modele (3B-11B) dla studentów i NGO.
- `index.html` - prosta strona z kalkulatorem doboru modelu (działa od razu w przeglądarce / na GitHub Pages).

## Jak uruchomić `check_hardware.py`

Wymaga tylko Pythona 3.10+ (nie trzeba instalować nic przez `pip`):

```bash
python check_hardware.py
```

Można też zasymulować inny komputer, np. zwykły laptop z 16 GB RAM bez dedykowanej karty:

```bash
python check_hardware.py --ram 16 --vram 0
```

Testy:

```bash
python -m unittest discover -s tests -v
```

## Szybka ściągawka: jaki model na jaki laptop?

| Sprzęt | Polecane modele (GGUF `Q4_K_M`) | Do czego wystarczy |
| :--- | :--- | :--- |
| 8 GB RAM (CPU) | `Qwen2.5-3B-Instruct`, `Llama-3.2-3B-Instruct` | Krótsze streszczenia, fiszki, poprawa tekstu |
| 16 GB RAM (CPU) | `Bielik-4.5B-v3.0-Instruct`, `Qwen2.5-7B-Instruct` | Dobra polszczyzna, notatki z wykładów, kolokwia |
| 8 GB VRAM | `Bielik-11B-v2.3-Instruct`, `Qwen2.5-7B` (`Q5_K_M`) | Płynna praca po polsku, lokalny RAG na PDF-ach |
| 12-16 GB VRAM | `Bielik-11B` (`Q6_K`/`Q8_0`), `Qwen2.5-14B` (`Q4_K_M`) | Długie dokumenty PDF, szybkie testy i porównania |

## Szybki start bez kodu

1. Zainstaluj darmowe **LM Studio** (https://lmstudio.ai/) albo **Jan** (https://jan.ai/).
2. Wyszukaj model z tabelki wyżej (z dopiskiem `Q4_K_M`) i pobierz go.
3. Załaduj model w czacie, wyłącz Wi-Fi i sprawdź, że odpowiada całkowicie offline.

## Co planuję dodać dalej

- konkretne pomiary zużycia RAM/VRAM i prędkości (tokeny/s) na różnych modelach (Bielik, Qwen, Llama),
- prostą instrukcję lokalnego RAG (praca z własnymi plikami PDF offline),
- krótkie nagrania ekranu krok po kroku z polskimi napisami.

Licencja: MIT.
