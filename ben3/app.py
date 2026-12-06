import os, uuid, threading, traceback, glob
from flask import Flask, render_template, request, jsonify
from PIL import Image, ImageFilter
import numpy as np

app = Flask(__name__)
app.config["MAX_CONTENT_LENGTH"] = 20 * 1024 * 1024
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
OUTPUT_DIR = os.path.join(BASE_DIR, "static", "outputs")
os.makedirs(OUTPUT_DIR, exist_ok=True)

model = None
model_loading = True
model_error = None

def load_model():
    global model, model_loading, model_error
    try:
        import transformers
        print(f"transformers version: {transformers.__version__}", flush=True)
        from ben3 import BEN3
        try:
            print("Proba 1: BEN3.from_pretrained...", flush=True)
            model = BEN3.from_pretrained("PramaLLC/BEN3", device="cpu")
            print("OK - zaladowano normalnie", flush=True)
        except Exception as e1:
            print(f"Proba 1 nieudana: {str(e1)[:300]}", flush=True)
            print("Proba 2: przemapowanie kluczy", flush=True)
            import torch
            from huggingface_hub import snapshot_download
            repo_dir = snapshot_download("PramaLLC/BEN3")
            src = os.path.join(repo_dir, "ben3.pth")
            sd = torch.load(src, map_location="cpu", weights_only=False)
            if isinstance(sd, dict) and "state_dict" in sd:
                sd = sd["state_dict"]
            fixed = {}
            for k, v in sd.items():
                nk = k.replace("encoder.layer.", "encoder.model.layer.", 1) if k.startswith("encoder.layer.") else k
                fixed[nk] = v
            fixed_path = os.path.join(BASE_DIR, "ben3_fixed.pth")
            torch.save(fixed, fixed_path)
            model = BEN3(fixed_path, device="cpu")
            print("OK - zaladowano po latce", flush=True)
        model_loading = False
        print("Gotowy: http://127.0.0.1:5000", flush=True)
    except Exception as e:
        model_loading = False
        model_error = str(e)[:2000]
        traceback.print_exc()

threading.Thread(target=load_model, daemon=True).start()

@app.route("/")
def index():
    return render_template("index.html")

@app.route("/status")
def status():
    return jsonify({"ready": model is not None, "loading": model_loading, "error": model_error})

@app.route("/reset", methods=["POST"])
def reset():
    return jsonify({"ok": True, "note": "RESET resetuje tylko www, pliki kasuje /delete_outputs"})

@app.route("/delete_outputs", methods=["POST"])
def delete_outputs():
    deleted = 0
    try:
        for f in glob.glob(os.path.join(OUTPUT_DIR, "*.png")):
            try:
                os.remove(f)
                deleted += 1
            except: pass
        print(f"USUN WYNIKI: usunieto {deleted} plikow z outputs", flush=True)
    except Exception as e:
        print(f"USUN WYNIKI blad: {e}", flush=True)
        return jsonify({"ok": False, "error": str(e)}), 500
    return jsonify({"ok": True, "deleted": deleted, "count": deleted})

@app.route("/save_edit", methods=["POST"])
def save_edit():
    if "image" not in request.files:
        return jsonify({"error": "Brak edytowanego obrazu"}), 400
    file = request.files["image"]
    try:
        img = Image.open(file.stream)
        if img.mode != "RGBA":
            img = img.convert("RGBA")
        uid = uuid.uuid4().hex[:8]
        fname = f"{uid}_edited.png"
        img.save(os.path.join(OUTPUT_DIR, fname))
        url = f"/static/outputs/{fname}"
        print(f"SAVE_EDIT: zapisano {fname} {img.size}", flush=True)
        return jsonify({"ok": True, "url": url, "filename": fname})
    except Exception as e:
        traceback.print_exc()
        return jsonify({"error": str(e)}), 500

def apply_feather(mask_pil, feather, dilate):
    m = mask_pil.convert("L")
    if dilate > 0:
        size = int(dilate * 2 + 1)
        m = m.filter(ImageFilter.MaxFilter(size=size))
    elif dilate < 0:
        size = int(abs(dilate) * 2 + 1)
        m = m.filter(ImageFilter.MinFilter(size=size))
    if feather > 0:
        m = m.filter(ImageFilter.GaussianBlur(radius=float(feather)))
    return m

@app.route("/process", methods=["POST"])
def process():
    if model is None:
        return jsonify({"error": "Model sie jeszcze laduje"}), 503
    if "image" not in request.files:
        return jsonify({"error": "Brak pliku"}), 400
    file = request.files["image"]
    if file.filename == "":
        return jsonify({"error": "Brak pliku"}), 400

    def flag(name, default):
        v = request.form.get(name)
        if v is None:
            return default
        return v in ("1", "true", "True", "on", "checked")

    want_fg = flag("want_fg", True)
    want_mask = flag("want_mask", False)
    want_white = flag("want_white", False)

    try:
        feather = float(request.form.get("feather", 2.0))
    except:
        feather = 2.0
    try:
        dilate = int(float(request.form.get("dilate", 1)))
    except:
        dilate = 1
    feather = max(0.0, min(30.0, feather))
    dilate = max(-6, min(15, dilate))

    if not (want_fg or want_mask or want_white):
        return jsonify({"error": "Zaznacz min. 1 output: WYNIK, MASKA albo NA BIAŁYM."}), 400

    try:
        img = Image.open(file.stream)
        if img.mode != "RGB":
            img = img.convert("RGB")
        foreground_raw, mask_raw = model.inference(img)
        mask_soft = apply_feather(mask_raw, feather, dilate)
        r, g, b = img.split()
        foreground = Image.merge("RGBA", (r, g, b, mask_soft))
        mask_np = np.array(mask_soft)
        uid = uuid.uuid4().hex[:8]
        img.save(os.path.join(OUTPUT_DIR, f"{uid}_orig.png"))
        result = {
            "original": f"/static/outputs/{uid}_orig.png",
            "foreground": None,
            "mask": None,
            "white": None,
            "green": None,
            "mask_mean": float(mask_np.mean()),
            "transparent_pct": float((mask_np < 10).mean()*100),
            "feather": feather,
            "dilate": dilate,
        }
        if want_fg:
            foreground.save(os.path.join(OUTPUT_DIR, f"{uid}_fg.png"))
            result["foreground"] = f"/static/outputs/{uid}_fg.png"
        if want_mask:
            mask_soft.save(os.path.join(OUTPUT_DIR, f"{uid}_mask.png"))
            result["mask"] = f"/static/outputs/{uid}_mask.png"
        if want_white:
            white_bg = Image.new("RGB", foreground.size, (255, 255, 255))
            white_bg.paste(foreground, mask=foreground.split()[3])
            white_bg.save(os.path.join(OUTPUT_DIR, f"{uid}_white.png"))
            result["white"] = f"/static/outputs/{uid}_white.png"
        print(f"PROCESS: fg={want_fg} mask={want_mask} white={want_white} feather={feather} dilate={dilate} uid={uid}", flush=True)
        return jsonify(result)
    except Exception as e:
        traceback.print_exc()
        return jsonify({"error": str(e)}), 500

if __name__ == "__main__":
    print("Serwer startuje na http://127.0.0.1:5000", flush=True)
    app.run(host="127.0.0.1", port=5000, debug=False, use_reloader=False)
