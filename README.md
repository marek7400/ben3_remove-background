# BEN3 — Usuwanie tła ze zdjęć (CPU, Flask)

MODEL: https://huggingface.co/PramaLLC/BEN3 (465MB)

Usuwanie tła ze zdjęć na CPU. Tylko obrazy, bez wideo. -SPECJALNA MOJA WERSJA (oryginał ma wsparcie GPU i usuwanie tła z wideo)

Interfejs www z suwakiem przed / po, Feather, ręczną edycją pędzlem i przełącznikiem języka PL / EN.

<img width="1200" height="1470" alt="b1" src="https://github.com/user-attachments/assets/a37eb496-fb60-404c-8602-37d7e2d188a9" />

<br><br>

<img width="1200" height="1657" alt="b2" src="https://github.com/user-attachments/assets/f389c90f-2ff3-4b2d-9efa-34f0bdca7f87" />

<br><br>

[Python](https://img.shields.io/badge/Python-3.10%2B-blue)
[Flask](https://img.shields.io/badge/Flask-3.x-black)
[CPU](https://img.shields.io/badge/CPU-only-green)

> English version: [README_EN.md](README_EN.md)

---

## Funkcje

- **BEN3** (`PramaLLC/BEN3`) — tylko CPU, bez GPU
- **Tylko zdjęcia** — JPG / PNG / WEBP, max 20 MB
- **Suwak przed / po** — kółko `↔`, dociąga do 0% i 100%, podwójne kliknięcie = środek
- **Checkboxy outputów** — tworzony jest tylko zaznaczony output. Domyślnie tylko **WYNIK**
  - `WYNIK` — PNG bez tła (RGBA)
  - `MASKA` — maska w skali szarości
  - `NA BIAŁYM` — wynik na białym tle
- **Feather** — miękkość krawędzi, `0 - 30 px`
- **Rozszerz maskę** — `-6 - +15 px`, chwytanie włosów
- **Presety:** Ostre `0`, Standard `2`, Włosy `4`
- **EDYCJA** — ręczne malowanie pędzlem
  - `Usuń` — malujesz co ma zniknąć
  - `Przywróć` — malujesz co ma wrócić, piksele brane z oryginału
  - `Pędzel` — `5 - 360 px`
  - `Twardość` — `0 - 100%`, `100%` = ostro, za jednym razem, `20-30%` = miękko, do włosów
  - `Cofnij`, `Wyczyść poprawki`, `Zapisz edycję jako nowy WYNIK`
  - Widać kółko pędzla i czerwony ślad malowania
- **RESET** — czyści tylko interfejs www, nie kasuje plików
- **USUŃ WYNIKI** — kasuje utworzone pliki z `static/outputs/`
- **PL / EN** — przełącznik języka na stronie, zapamiętywany w przeglądarce

## Wymagania

- Python 3.10+
- Windows / Linux / macOS
- CPU — GPU nie jest wymagane
- ~2 GB RAM na model + zdjęcie

## Instalacja

```bash
git clone https://github.com/<twoj-login>/ben3-flask.git
cd ben3-flask

python -m venv venv
# Windows:
venv\Scripts\activate
# Linux / macOS:
# source venv/bin/activate

pip install -r requirements.txt
```

`requirements.txt`:

```
flask
torch --index-url https://download.pytorch.org/whl/cpu
transformers==4.57.6
huggingface_hub
Pillow
numpy
ben3 @ git+https://github.com/PramaLLC/BEN3.git
```

> Ważne: trzymaj `transformers==4.57.6`. Nowsze `transformers 5.x` zmienia nazwy kluczy w `state_dict` i model się nie wczytuje.

## Uruchomienie

```bash
python app_v9.py
```

Otwórz:

```
http://127.0.0.1:5000
```

Pierwsze uruchomienie pobiera model `PramaLLC/BEN3` z Hugging Face i może potrwać kilka minut. Nie zamykaj terminala — status `Model ładuje się na CPU...` zniknie, gdy model będzie gotowy.

## Użycie

1. Wgraj zdjęcie — przeciągnij albo kliknij pole.
2. Zaznacz outputy: `WYNIK` / `MASKA` / `NA BIAŁYM`.
3. Ustaw `Feather` i `Rozszerz maskę`.
   - Produkt na ostro: `Ostre • 0`
   - Portret / włosy: `Włosy • 4`
4. Kliknij **Usuń tło**.
5. Porównaj suwakiem przed / po.
6. Jeśli trzeba, wejdź w **EDYCJA** i popraw pędzlem, potem **Zapisz edycję**.
7. Pobierz PNG.
8. **RESET** — czyści stronę. **USUŃ WYNIKI** — kasuje pliki z `static/outputs/`.

## Feather — włosy

Model daje twardą maskę i może ucinać cienkie włosy. `Feather` rozmywa krawędź maski (`GaussianBlur`), a `Rozszerz maskę` lekko ją powiększa (`MaxFilter`).

| Zdjęcie | Feather | Rozszerz |
| :--- | :--- | :--- |
| Produkt / przedmiot | `0` | `0` |
| Standard | `2` | `+1` |
| Włosy / futro | `4 - 6` | `+2 - +3` |

Za duży Feather = biała poświata / halo dookoła. Wtedy zejdź na `3` i `+1`.

## EDYCJA — ręczne poprawki

- **Usuń** — wymazuje WYNIK, widać szachownicę + czerwony ślad.
- **Przywróć** — maluje piksele z **oryginału**, więc przywróci też to, co model wyciął.
- **Twardość 100%** — zamalowuje / przywraca za jednym pociągnięciem, ostro.
- **Twardość 20-30%** — miękko, do włosów i przejść.
- **Pędzel 40 px** — standard, do włosów `15-25`, do dużych plam `80-120`.

## Pliki

```
ben3-flask/
├── app_v9.py                  # backend Flask (aktualny)
├── requirements.txt
├── README.md                  # ten plik (PL)
├── README_EN.md               # English version
├── static/
│   └── outputs/               # generowane PNG: *_orig.png, *_fg.png, *_mask.png, *_white.png, *_edited.png
└── templates/
    └── index.html             # frontend (aktualny, z PL/EN)
```

## Endpointy

| Endpoint | Metoda | Opis |
| :--- | :--- | :--- |
| `/` | GET | Strona główna |
| `/status` | GET | `{ ready, loading, error }` |
| `/process` | POST | `image`, `want_fg`, `want_mask`, `want_white`, `feather`, `dilate` |
| `/save_edit` | POST | `image` (PNG z EDYCJI) → zapisuje `*_edited.png` |
| `/delete_outputs` | POST | Kasuje `*.png` z `static/outputs/` |
| `/reset` | POST | Tylko zgodność, nic nie kasuje |

## Język PL / EN

Przycisk **PL / EN** w prawym górnym rogu strony. Wybór zapisywany w `localStorage`, więc po odświeżeniu zostaje.

## Rozwiązywanie problemów

**`ERR_CONNECTION_REFUSED`**
- Serwer nie działa. Uruchom `python app_v9.py` i otwórz `http://127.0.0.1:5000` z portem `:5000`.

**`state_dict missing / unexpected keys`**
- Zła wersja `transformers`. Zainstaluj `transformers==4.57.6`:
  ```bash
  pip install transformers==4.57.6
  ```

**Suwak pokazuje to samo zdjęcie**
- Wcześniej: transparentny WYNIK nałożony na oryginał wyglądał tak samo. Teraz WYNIK jest na szachownicy, a suwak porównuje WYNIK / oryginał.

**EDYCJA pokazuje oryginał zamiast WYNIKU**
- Stara wersja odtwarzała WYNIK z `oryginał + maska`. Nowa maluje bezpośrednio na WYNIKU.

**Przywróć nic nie przywraca**
- Stara wersja malowała z WYNIKU, którego już nie było. Nowa maluje z oryginału.

**Za wolno na CPU**
- Zmniejsz zdjęcie przed wgraniem albo daj mniejszy Feather. Model liczy na CPU, duże zdjęcie = dłużej.

## Licencja

Model BEN3: sprawdź licencję w repo `PramaLLC/BEN3` i na Hugging Face. Kod Flask / frontend w tym repo — do użytku własnego.
