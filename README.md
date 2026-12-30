# Otwarta Akademia Lokalnego AI

[![Tests](https://github.com/dominikdryp/otwarta-akademia-lokalnego-ai/actions/workflows/tests.yml/badge.svg)](https://github.com/dominikdryp/otwarta-akademia-lokalnego-ai/actions/workflows/tests.yml)

Zbieram tu proste narzędzia, notatki i szablony dla osób nietechnicznych (głównie studentów innych kierunków i małych organizacji), które chcą odpalić darmowy model AI lokalnie na swoim komputerze. Bez abonamentów, bez wysyłania prywatnych notatek czy dokumentów do chmury i bez pisania kodu.

Pomysł wziął się z tego, że na praktykach w urzędzie i zakładzie karnym widziałem, jak pilnuje się prywatności danych, a na studiach (Sztuczna Inteligencja na PP) znajomi z innych kierunków często pytają, czy da się korzystać z AI za darmo i offline.

## Najprostszy start (w przeglądarce, bez instalacji)

Nie musisz instalować Pythona ani niczego uruchamiać w terminalu. Otwórz gotowy kalkulator i bibliotekę promptów prosto w przeglądarce:

**https://dominikdryp.github.io/otwarta-akademia-lokalnego-ai/**

Na stronie działa przycisk **„Wykryj mój sprzęt”**, który odczytuje model karty graficznej (WebGL) i wątki CPU prosto w przeglądarce oraz od razu podpowiada darmowy model GGUF.

## Co jest w repo na ten moment

- `index.html` - strona z kalkulatorem doboru modelu, automatycznym wykrywaniem sprzętu w przeglądarce, tabelą modeli i gotowymi promptami (działa na GitHub Pages).
- `szablony/` - krótkie, sprawdzone prompty pod mniejsze modele (3B-11B) dla studentów i NGO.
- `check_hardware.py` - opcjonalny skrypt CLI w czystym Pythonie (bez `pip`), który dokładnie odczytuje RAM i VRAM bezpośrednio z systemu.
- `tests/test_check_hardware.py` - testy jednostkowe (`unittest`) uruchamiane automatycznie w GitHub Actions.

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

## Dokładniejszy odczyt w terminalu (`check_hardware.py`, opcjonalnie)

Przeglądarki ze względów prywatności obcinają informację o pamięci RAM maksymalnie do 8 GB i nie podają dokładnego VRAM karty graficznej. Jeśli chcesz dokładny odczyt z systemu (Windows / Linux / macOS), możesz uruchomić skrypt w Pythonie 3.10+ (bez zewnętrznych bibliotek):

```bash
python check_hardware.py
```

Symulacja innego komputera (np. 16 GB RAM bez dedykowanej karty):

```bash
python check_hardware.py --ram 16 --vram 0
```

Testy jednostkowe:

```bash
python -m unittest discover -s tests -v
```

## Co planuję dodać dalej

- konkretne pomiary zużycia RAM/VRAM i prędkości (tokeny/s) na różnych modelach (Bielik, Qwen, Llama),
- prostą instrukcję lokalnego RAG (praca z własnymi plikami PDF offline),
- krótkie nagrania ekranu krok po kroku z polskimi napisami.

Licencja: MIT.
