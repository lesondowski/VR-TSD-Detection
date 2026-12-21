"""Extract saved notebook evidence without training or exporting notebook secrets."""
from __future__ import annotations

import base64
import hashlib
import io
import json
import re
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "docs" / "report_assets"
OUT.mkdir(parents=True, exist_ok=True)
manifest = {"review_date": "2026-12-20", "execution": "saved outputs only; no training", "sources": {}, "assets": {}}


def notebook(name):
    path = ROOT / "notebooks" / name
    manifest["sources"][name] = {"sha256": hashlib.sha256(path.read_bytes()).hexdigest()}
    return json.loads(path.read_text(encoding="utf-8"))


def record(path, name, cell, output=None, **extra):
    manifest["assets"][path.name] = {"notebook": name, "cell_1_based": cell,
        "output_1_based": output, "sha256": hashlib.sha256(path.read_bytes()).hexdigest(), **extra}


def tables(nb, cell):
    result = []
    for idx, output in enumerate(nb["cells"][cell - 1].get("outputs", []), 1):
        data = output.get("data", {})
        html = data.get("text/html")
        if html:
            html = "".join(html) if isinstance(html, list) else html
            if "<table" in html:
                for frame in pd.read_html(io.StringIO(html)):
                    if isinstance(frame.columns, pd.MultiIndex):
                        frame.columns = [next((str(x) for x in reversed(col) if not str(x).startswith("Unnamed:")),
                                              "index") for col in frame.columns]
                    if str(frame.columns[0]).startswith("Unnamed:") or frame.columns[0] == "index":
                        values = frame.iloc[:, 0].astype(str).tolist()
                        if values == [str(i) for i in range(len(frame))]:
                            frame = frame.iloc[:, 1:]
                        else:
                            frame = frame.rename(columns={frame.columns[0]: "statistic"})
                    result.append((idx, frame))
    return result


def write_table(frame, filename, name, cell, output):
    path = OUT / filename
    frame.to_csv(path, index=False, encoding="utf-8-sig")
    truncated = frame.astype(str).eq("...").any().any()
    record(path, name, cell, output, rows=len(frame), saved_display_truncated=bool(truncated))


def png(nb, name, cell, image_index, filename):
    outputs = [(idx, o["data"]["image/png"]) for idx, o in enumerate(nb["cells"][cell - 1].get("outputs", []), 1)
               if "image/png" in o.get("data", {})]
    output, encoded = outputs[image_index]
    path = OUT / filename
    path.write_bytes(base64.b64decode("".join(encoded) if isinstance(encoded, list) else encoded))
    record(path, name, cell, output)


eda = notebook("Preprocessing.ipynb")
res = notebook("Resnet.ipynb")
yolo = notebook("Yolo_v26s.ipynb")

for cell in (13, 15, 19, 21, 23, 27, 31):
    for j, (output, frame) in enumerate(tables(eda, cell), 1):
        write_table(frame, f"eda_cell_{cell:02d}_table_{j}.csv", "Preprocessing.ipynb", cell, output)

for cell, image_index, filename in [(19, 0, "eda_class_distribution.png"), (23, 0, "eda_bbox_geometry.png"),
        (27, 0, "eda_signs_per_image.png"), (29, 0, "eda_crop_samples.png"),
        (31, 0, "eda_image_quality.png"), (31, 1, "eda_low_quality_samples.png")]:
    png(eda, "Preprocessing.ipynb", cell, image_index, filename)

for i in range(1, 4):
    png(eda, "Preprocessing.ipynb", 19, i, f"eda_class_distribution_{i + 1}.png")

for cell, label in ((17, "resnet"), (19, "fasterrcnn")):
    rows = [(output, frame) for output, frame in tables(res, cell) if "epoch" in frame.columns]
    history = pd.concat([f for _, f in rows], ignore_index=True)
    assert len(history) == 10 and history.epoch.tolist() == list(range(1, 11))
    write_table(history, f"{label}_history.csv", "Resnet.ipynb", cell, None)
    png(res, "Resnet.ipynb", cell, 0, f"{label}_history.png")

for j, (output, frame) in enumerate(tables(res, 21), 1):
    write_table(frame, f"resnet_best_validation_table_{j}.csv", "Resnet.ipynb", 21, output)

log = "\n".join("".join(o.get("text", [])) for o in yolo["cells"][18]["outputs"])
log = re.sub(r"\x1b\[[0-?]*[ -/]*[@-~]", "", log)
num = r"[\d.eE+\-]+"
training = re.compile(rf"^\s*(\d+)/100\s+({num})G\s+({num})\s+({num})\s+({num})\s+\d+\s+640:", re.M)
aggregate = re.compile(rf"^\s*all\s+(\d+)\s+(\d+)\s+({num})\s+({num})\s+({num})\s+({num})\s*$", re.M)
matches = list(training.finditer(log))
history = []
for i, match in enumerate(matches):
    end = matches[i + 1].start() if i + 1 < len(matches) else log.index("100 epochs completed")
    val = aggregate.search(log, match.end(), end)
    assert val is not None
    history.append(dict(zip(["epoch", "gpu_mem_gb", "train_box_loss", "train_cls_loss", "train_l1_loss", "val_images",
        "val_instances", "val_precision", "val_recall", "val_map50", "val_map50_95"],
        [int(match[1]), *map(float, match.groups()[1:]), int(val[1]), int(val[2]), *map(float, val.groups()[2:])])) )
history = pd.DataFrame(history)
assert len(history) == 100 and history.epoch.tolist() == list(range(1, 101))
write_table(history, "yolo26s_history.csv", "Yolo_v26s.ipynb", 19, None)

best_log = log[log.index("Validating /kaggle/working/runs/detect/train-4/weights/best.pt"):]
best = aggregate.search(best_log)
assert best and best.groups() == ("1598", "2981", "0.945", "0.859", "0.892", "0.721")
best_path = OUT / "yolo26s_best_validation.txt"
best_path.write_text(best_log, encoding="utf-8")
record(best_path, "Yolo_v26s.ipynb", 19)
per_class = []
for line in best_log.splitlines():
    cols = line.split()
    if len(cols) == 7 and cols[0] != "all":
        try:
            per_class.append([cols[0], int(cols[1]), int(cols[2]), *map(float, cols[3:])])
        except ValueError:
            pass
per_class = pd.DataFrame(per_class, columns=["class_name", "images", "instances", "precision", "recall", "AP50", "AP50_95"])
assert len(per_class) == 49 and per_class.instances.sum() == 2981
write_table(per_class, "yolo26s_per_class.csv", "Yolo_v26s.ipynb", 19, None)

comparison = []
for filename, info in list(manifest["assets"].items()):
    path = OUT / filename
    if filename.endswith(".csv"):
        continue
    if filename.endswith(".png"):
        from PIL import Image
        with Image.open(path) as im:
            im.verify()

manifest["verification"] = {"resnet_epochs": 10, "fasterrcnn_epochs": 10, "yolo_epochs": 100,
    "best_validation_images": int(best[1]), "best_validation_instances": int(best[2]), "yolo_per_class_rows": 49,
    "best_validation": dict(zip(["precision", "recall", "mAP50", "mAP50_95"], map(float, best.groups()[2:]))),
    "no_baseline_output": True, "no_yolo_test_output": True,
    "resnet_final_test_disabled": "RUN_FINAL_TEST = False" in "".join(res["cells"][26]["source"]),
    "yolo_60_epoch_output_count": len(yolo["cells"][20].get("outputs", [])),
    "yolo_onnx_export_output_count": len(yolo["cells"][21].get("outputs", []))}
(OUT / "provenance.json").write_text(json.dumps(manifest, ensure_ascii=False, indent=2), encoding="utf-8")
print(json.dumps(manifest["verification"], ensure_ascii=False, indent=2))
print("Extracted assets:", len(manifest["assets"]))
