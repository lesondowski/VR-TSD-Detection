
import base64
from collections import Counter
from io import BytesIO

from PIL import Image

from app.core.model_loader import load_model


# Load model một lần khi service được khởi tạo
model = load_model()


def encode_image(image):
    """
    Chuyển ảnh PIL thành Base64 Data URL.

    Args:
        image: Ảnh PIL.

    Returns:
        str: Ảnh được mã hóa dưới dạng Base64 Data URL.
    """

    buffer = BytesIO()

    image.save(buffer, format="JPEG", quality=90)

    image_bytes = buffer.getvalue()

    base64_string = base64.b64encode(
        image_bytes
    ).decode("utf-8")

    return f"data:image/jpeg;base64,{base64_string}"


def predict_image(image):
    """
    Nhận diện biển báo giao thông trong ảnh.

    Args:
        image: Ảnh đầu vào dạng PIL.

    Returns:
        dict: Kết quả nhận diện, thống kê và hai ảnh.
    """

    # Bước 1: Giữ lại ảnh gốc
    original_image = image.copy().convert("RGB")

    # Bước 2: Chạy dự đoán
    results = model.predict(
        source=original_image,
        conf=0.25,
        verbose=False
    )

    result = results[0]

    # Bước 3: Tạo ảnh sau dự đoán có bounding box
    annotated_array = result.plot()

    annotated_image = Image.fromarray(
        annotated_array[:, :, ::-1]
    )

    # Bước 4: Mã hóa hai ảnh thành Base64
    original_base64 = encode_image(original_image)
    annotated_base64 = encode_image(annotated_image)

    # Bước 5: Lấy thông tin từng biển báo
    detections = []

    for box in result.boxes:
        class_id = int(box.cls.item())
        confidence = float(box.conf.item())

        x1, y1, x2, y2 = [
            float(value)
            for value in box.xyxy[0].tolist()
        ]

        detections.append({
            "class_id": class_id,
            "class_name": result.names[class_id],
            "confidence": round(confidence, 4),
            "bbox": {
                "x1": round(x1, 2),
                "y1": round(y1, 2),
                "x2": round(x2, 2),
                "y2": round(y2, 2)
            }
        })

    # Bước 6: Thống kê số lượng theo lớp
    class_counts = Counter(
        item["class_name"] for item in detections
    )

    # Bước 7: Trả về kết quả
    return {
        "images": {
            "original": original_base64,
            "annotated": annotated_base64
        },
        "image_size": {
            "height": result.orig_shape[0],
            "width": result.orig_shape[1]
        },
        "total_detections": len(detections),
        "class_counts": dict(class_counts),
        "detections": detections
    }
