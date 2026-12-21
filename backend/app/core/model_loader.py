
from pathlib import Path
from ultralytics import YOLO


# Xác định đường dẫn gốc của dự án
PROJECT_ROOT = Path(__file__).resolve().parents[3]

# Đường dẫn đến file model
MODEL_PATH = PROJECT_ROOT / "models" / "VRSTDRBF.pt"


def load_model() -> YOLO:
    """
    Load mô hình YOLO đã được huấn luyện.

    Returns:
        YOLO: Mô hình YOLO sẵn sàng cho inference.
    """
    if not MODEL_PATH.exists():
        raise FileNotFoundError(
            f"Không tìm thấy model tại: {MODEL_PATH}"
        )

    model = YOLO(str(MODEL_PATH))

    return model
