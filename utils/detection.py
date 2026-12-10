
from ultralytics import YOLO
from pathlib import Path

MODEL_DIR = Path(__file__).resolve().parent.parent / "models"
MODEL_PATH = MODEL_DIR / "best3.pt"

model = YOLO(str(MODEL_PATH))

REQUIRED_CLASSES = [
    "helmet",
    "vest",
    "idcard",
    "gloves",
    "boots"
]


def detect_apd(image_path, confidence=0.10):
    results = model.predict(
        source=image_path,
        conf=confidence,
        iou=0.50,
        imgsz=1280,
        max_det=100,
        agnostic_nms=False,
        verbose=False
    )

    detected = set()

    class_thresholds = {
        "helmet": 0.20,
        "vest": 0.20,
        "idcard": 0.10,
        "gloves": 0.60,
        "boots": 0.20
    }

    for box in results[0].boxes:
        class_id = int(box.cls[0])
        class_name = model.names[class_id]
        score = float(box.conf[0])

        if class_name == "id_card":
            class_name = "idcard"

        threshold = class_thresholds.get(class_name, 0.20)

        if score >= threshold:
            detected.add(class_name)

    missing = [
        item for item in REQUIRED_CLASSES
        if item not in detected
    ]

    status = "APD LENGKAP" if not missing else "APD TIDAK LENGKAP"

    return {
        "status": status,
        "detected": sorted(detected),
        "missing": missing,
        "results": results
    }
