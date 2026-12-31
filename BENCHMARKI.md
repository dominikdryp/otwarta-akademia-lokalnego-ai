# Pomiary prędkości i jakości modeli lokalnych (RTX 2050 4 GB VRAM)

Zestaw własnych pomiarów 5 aktualnych, otwartych modeli językowych w formacie GGUF (`Q4_K_M`) na podstawowym laptopie studenckim z kartą 4 GB VRAM. Celem testu jest sprawdzenie, jakie modele działają płynnie na takim sprzęcie, ile daje karta graficzna względem samego procesora oraz w którym momencie kończy się pamięć 4 GB VRAM.

## Środowisko i metodologia

- **Data pomiarów:** 31 grudnia 2026 r.
- **System:** Windows 11
- **Procesor:** Intel Core i5-11320H @ 3.20 GHz (4 rdzenie / 8 wątków)
- **Pamięć RAM:** 16 GB (15,8 GB dostępne)
- **Karta graficzna:** NVIDIA GeForce RTX 2050 Laptop (4 GB VRAM, sterownik 581.80)
- **Silnik:** KoboldCpp `1.127.1` (Flash Attention włączone domyślnie)
- **Warunki testu:** Pomiary wykonano na zasilaniu sieciowym, bez uruchomionych w tle aplikacji obciążających GPU i RAM. Wszystkie modele testowano w kwantyzacji `Q4_K_M` przy kontekście `4096` tokenów.

### Użyte komendy (test wydajności `--benchmark`, 3968 tokenów promptu + 128 tokenów generowania)

Tryb CUDA (z kartą RTX 2050):

```powershell
koboldcpp.exe --skiplauncher --model <plik.gguf> --usecuda --autofit --autofitpadding 256 --quantkv q8_0 --contextsize 4096 --genlimit 128 --benchmark
```

*Dlaczego te flagi:* domyślny zapas `--autofitpadding` wynosi w KoboldCpp 1024 MB (25% całej pamięci karty 4 GB), przez co część warstw mniejszych modeli niepotrzebnie spada na CPU. Obniżenie marginesu do `256 MB` oraz 8-bitowa kwantyzacja pamięci podręcznej KV (`--quantkv q8_0`) pozwalają zmieścić pełne modele klasy 3-4,5B w 4 GB VRAM.

Tryb CPU (dla porównania, bez akceleracji GPU):

```powershell
koboldcpp.exe --skiplauncher --model <plik.gguf> --usecpu --gpulayers 0 --contextsize 4096 --genlimit 128 --benchmark
```

## 1. Wyniki wydajności (CUDA vs CPU)

| Model (`Q4_K_M`) | Rozmiar pliku | Warstwy na GPU (CUDA) | Bufor modelu w VRAM | CUDA: Prompt (T/s) | CUDA: Gen (T/s) | CPU: Prompt (T/s) | CPU: Gen (T/s) | Przyspieszenie Gen (CUDA vs CPU) |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| `Gemma-4-E2B-it` | 3,11 GB | 36 / 36 (100%) | 1408 MiB | 6058,02 | **49,67** | 147,19 | 13,47 | 3,7x |
| `Llama-3.2-3B-Instruct` | 2,02 GB | 29 / 29 (100%) | 1918 MiB | 2327,27 | **37,37** | 26,53 | 3,42 | 10,9x |
| `Bielik-4.5B-v3.0-Instruct` | 2,88 GB | 61 / 61 (100%) | 2710 MiB | 1110,24 | **27,99** | 17,99 | 4,31 | 6,5x |
| `Qwen3.5-4B` | 2,74 GB | 30 / 33 (91%) | 2393 MiB | 1152,48 | **24,34** | 20,66 | 5,55 | 4,4x |
| `Bielik-11B-v3.2-Instruct` | 6,72 GB | 21 / 51 (41%) | 2614 MiB | 231,97 | **3,60** | 9,95 | 1,45 | 2,5x |

*Uwaga do `Gemma-4-E2B-it`:* mimo rozmiaru pliku 3,11 GB w pamięci VRAM zajęła tylko ~1,41 GB, ponieważ część wag warstw osadzeń (Per-Layer Embeddings) działa po stronie CPU, co daje bardzo wysoką prędkość zarówno na GPU, jak i na samym procesorze.

## 2. Test jakościowy (2 identyczne zadania na CUDA)

Sama prędkość w tokenach na sekundę nie wystarczy, żeby wybrać dobry model do nauki albo pracy z dokumentami. Każdy z 5 modeli dostał przez lokalne API KoboldCpp (`/v1/chat/completions`, `temperature = 0.2`) dwa identyczne zadania (w domyślnym trybie bez bloku myślenia, dla `Qwen3.5-4B` tryb thinking był wyłączony, dla pełnej powtarzalności):

1. **Streszczenie notatki po polsku:** streszczenie krótkiej notatki z wykładu o algorytmie A* w dokładnie 3 punktach, bez dopisywania faktów spoza tekstu.
2. **Ekstrakcja ścisłego JSON-a:** wyciągnięcie ze zdania po polsku pól `przedmiot`, `termin`, `wymagania` (lista) i `czy_obowiazkowe` (boolean) jako czysty JSON bez znaczników markdown i komentarza.

| Model | Zadanie 1: Streszczenie PL (czas) | Zadanie 2: Ścisły JSON (czas) | Ocena praktyczna |
| :--- | :--- | :--- | :--- |
| `Gemma-4-E2B-it` | Poprawne 3 punkty, krótki wstęp, zapis LaTeX (`3,25 s`) | Czysty, poprawny JSON bez markdown (`1,40 s`) | Najszybszy model w teście, bardzo dobra dyscyplina formatowania |
| `Qwen3.5-4B` | Dokładnie 3 zwięzłe punkty bez zbędnego wstępu (`5,33 s`) | Czysty, poprawny JSON bez markdown (`2,78 s`) | Najbardziej zdyscyplinowany model 4B do notatek, logiki i JSON |
| `Bielik-4.5B-v3.0-Instruct` | Dokładnie 3 punkty bez wstępu, bardzo naturalna polszczyzna, najoszczędniejszy tokenizer: 158 tokenów promptu (`3,99 s`) | Dodał znaczniki kodu markdown (`json`) oraz zrobił literówkę w kluczu `"wymownannia"` (`3,27 s`) | Świetny do redagowania polskich tekstów i streszczeń, słabszy w ścisłym JSON |
| `Llama-3.2-3B-Instruct` | Poprawne 3 punkty z krótkim wstępem, mniej wydajny polski tokenizer: 224 tokeny promptu (`3,88 s`) | Poprawne dane, ale złamał zakaz dodawania znaczników kodu markdown (`1,77 s`) | Bardzo szybki, ale gorzej trzyma ścisłe instrukcje formatu niż Qwen3.5 i Gemma 4 |
| `Bielik-11B-v3.2-Instruct` | Dokładnie 3 precyzyjne punkty bez zbędnego wstępu (`48,87 s`) | Czysty, bezbłędny JSON bez markdown (`18,65 s`) | Najwyższa jakość i brak błędów `4.5B`, ale na 4 GB VRAM wyraźnie za wolny do codziennej pracy |

### Dodatkowy test: `Qwen3.5-4B` z włączonym trybem thinking (`--jinja --jinjathink true`)

Dla porównania te same 2 prompty uruchomiono na `Qwen3.5-4B` z wymuszonym trybem rozumowania (`--jinja --jinjathink true`, `temperature = 0.2`, limit `1500` tokenów). W obu zadaniach mały model w kwantyzacji `Q4_K_M` wpadł w pętlę nadmiernego sprawdzania własnej odpowiedzi (overthinking) i wyczerpał cały limit `1500/1500` tokenów bez zamknięcia bloku myślenia (`59,08 s` dla streszczenia i `58,60 s` dla JSON-a, wobec `5,33 s` i `2,78 s` bez thinking). Praktyczny wniosek: do codziennych prostych zadań (streszczenia, ekstrakcja JSON) na modelach 4B lepiej zostawić tryb thinking wyłączony, a włączać go dopiero do trudniejszych zadań logicznych z odpowiednio dobranym próbkowaniem (wyższa temperatura i kara za powtórzenia).

## 3. Główne wnioski

1. **4 GB VRAM wystarcza z zapasem do modeli klasy 3-4,5B:** `Gemma-4-E2B-it` (49,7 T/s), `Llama-3.2-3B` (37,4 T/s), `Bielik-4.5B` (28,0 T/s) i `Qwen3.5-4B` (24,3 T/s) generują tekst szybciej, niż człowiek jest w stanie go czytać. W porównaniu do samego CPU przyspieszenie wynosi od **3,7x do niemal 11x**.
2. **Szybkość to nie wszystko:** `Llama-3.2-3B` jest wyraźnie szybsza od `Qwen3.5-4B`, ale na tym samym polskim tekście zużyła o ponad 40% więcej tokenów niż `Bielik-4.5B` (224 vs 158) i nie posłuchała zakazu dodawania bloków markdown w JSON-ie.
3. **Co wybrać na laptop z 4 GB VRAM:** do codziennych polskich notatek i streszczeń świetnie wypada `Bielik-4.5B-v3.0-Instruct`, natomiast do zadań technicznych, kodu i ścisłego formatowania (JSON) najlepiej sprawdziły się `Qwen3.5-4B` oraz `Gemma-4-E2B-it`.
4. **Wyraźna bariera 4 GB VRAM przy modelach 11B+:** `Bielik-11B-v3.2-Instruct` poprawił wszystkie słabsze punkty wersji `4.5B` (bezbłędny, czysty JSON i świetna polszczyzna), ale na RTX 2050 zmieściło się tylko **21 z 51 warstw (41%)**. Spowodowało to spadek prędkości z `27,99 T/s` do **`3,60 T/s`** (prawie 8x wolniej) i wydłużyło krótkie streszczenie z 4 s do blisko 49 s. Do płynnej pracy z modelami klasy 11B-14B i lokalnym RAG na dłuższych dokumentach potrzebna jest karta graficzna z 12-16 GB VRAM (kolejny etap pomiarów projektu).
