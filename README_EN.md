# BEN3 — Image Background Removal (CPU, Flask)

Image background removal on CPU. Images only, no video. Web UI with before / after slider, Feather, manual brush editing and PL / EN language switch.

[Python](https://img.shields.io/badge/Python-3.10%2B-blue)
[Flask](https://img.shields.io/badge/Flask-3.x-black)
[CPU](https://img.shields.io/badge/CPU-only-green)

> Polish version: [README.md](README.md)

---

## Features

- **BEN3** (`PramaLLC/BEN3`) — CPU only, no GPU needed
- **Images only** — JPG / PNG / WEBP, max 20 MB
- **Before / After slider** — `↔` handle, drags to 0% and 100%, double-click = center
- **Output checkboxes** — only checked outputs are created. Default only **RESULT**
  - `RESULT` — PNG without background (RGBA)
  - `MASK` — grayscale mask
  - `ON WHITE` — result on white background
- **Feather** — edge softness, `0 - 30 px`
- **Expand mask** — `-6 - +15 px`, catches hair
- **Presets:** Sharp `0`, Standard `2`, Hair `4`
- **EDIT** — manual brush painting
  - `Remove` — paint what should disappear
  - `Restore` — paint what should come back, pixels taken from the original
  - `Brush` — `5 - 360 px`
  - `Hardness` — `0 - 100%`, `100%` = sharp, in one stroke, `20-30%` = soft, for hair
  - `Undo`, `Clear edits`, `Save edit as new RESULT`
  - Brush circle and red paint trace are visible
- **RESET** — clears only the web UI, does not delete files
- **DELETE RESULTS** — deletes created files from `static/outputs/`
- **PL / EN** — language switch on the page, remembered in the browser

## Requirements

- Python 3.10+
- Windows / Linux / macOS
- CPU — GPU not required
- ~2 GB RAM for model + image

## Installation

```bash
git clone https://github.com/<your-login>/ben3-flask.git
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

> Important: keep `transformers==4.57.6`. Newer `transformers 5.x` changes `state_dict` key names and the model fails to load.

## Run

```bash
python app_v9.py
```

Open:

```
http://127.0.0.1:5000
```

First run downloads the `PramaLLC/BEN3` model from Hugging Face and may take a few minutes. Do not close the terminal — `Model loading on CPU...` will disappear when the model is ready.

## Usage

1. Upload an image — drag & drop or click the box.
2. Check outputs: `RESULT` / `MASK` / `ON WHITE`.
3. Set `Feather` and `Expand mask`.
   - Sharp product: `Sharp • 0`
   - Portrait / hair: `Hair • 4`
4. Click **Remove background**.
5. Compare with the before / after slider.
6. If needed, go to **EDIT**, fix with the brush, then **Save edit**.
7. Download the PNG.
8. **RESET** — clears the page. **DELETE RESULTS** — deletes files from `static/outputs/`.

## Feather — hair

The model gives a hard mask and can cut thin hair. `Feather` blurs the mask edge (`GaussianBlur`), and `Expand mask` slightly enlarges it (`MaxFilter`).

| Image | Feather | Expand |
| :--- | :--- | :--- |
| Product / object | `0` | `0` |
| Standard | `2` | `+1` |
| Hair / fur | `4 - 6` | `+2 - +3` |

Too much Feather = white halo around the edges. Then go down to `3` and `+1`.

## EDIT — manual fixes

- **Remove** — erases RESULT, you see checkerboard + red trace.
- **Restore** — paints pixels from the **original**, so it also restores what the model cut off.
- **Hardness 100%** — paints / restores in one stroke, sharp.
- **Hardness 20-30%** — soft, for hair and transitions.
- **Brush 40 px** — standard, for hair `15-25`, for big areas `80-120`.

## Files

```
ben3-flask/
├── app_v9.py                  # Flask backend (current)
├── requirements.txt
├── README.md                  # Polish version
├── README_EN.md               # this file (EN)
├── static/
│   └── outputs/               # generated PNGs: *_orig.png, *_fg.png, *_mask.png, *_white.png, *_edited.png
└── templates/
    └── index.html             # frontend (current, with PL/EN)
```

## Endpoints

| Endpoint | Method | Description |
| :--- | :--- | :--- |
| `/` | GET | Main page |
| `/status` | GET | `{ ready, loading, error }` |
| `/process` | POST | `image`, `want_fg`, `want_mask`, `want_white`, `feather`, `dilate` |
| `/save_edit` | POST | `image` (PNG from EDIT) → saves `*_edited.png` |
| `/delete_outputs` | POST | Deletes `*.png` from `static/outputs/` |
| `/reset` | POST | Compatibility only, deletes nothing |

## Language PL / EN

**PL / EN** button in the top-right corner of the page. The choice is saved in `localStorage`, so it persists after refresh.

## Troubleshooting

**`ERR_CONNECTION_REFUSED`**
- Server is not running. Run `python app_v9.py` and open `http://127.0.0.1:5000` with port `:5000`.

**`state_dict missing / unexpected keys`**
- Wrong `transformers` version. Install `transformers==4.57.6`:
  ```bash
  pip install transformers==4.57.6
  ```

**Slider shows the same image**
- Previously: transparent RESULT over the original looked the same. Now RESULT is on checkerboard, and the slider compares RESULT / original.

**EDIT shows the original instead of RESULT**
- Old version rebuilt RESULT from `original + mask`. New version paints directly on RESULT.

**Restore restores nothing**
- Old version painted from RESULT, which no longer had that part. New version paints from the original.

**Too slow on CPU**
- Downscale the image before upload or use a smaller Feather. The model runs on CPU, big images take longer.

## License

BEN3 model: check the license in `PramaLLC/BEN3` repo and on Hugging Face. Flask / frontend code in this repo — for personal use.
