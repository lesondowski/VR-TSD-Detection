from fastapi.testclient import TestClient

from app.main import app
from pathlib import Path


client = TestClient(app)

# trường hợp người dùng gửi request nhưng không đính kèm ảnh
def test_predict_without_file():
    response = client.post("/api/v1/predictions/")

    assert response.status_code == 422

    assert response.json() == {
        "status": "failed",
        "success": False,
        "message": "Invalid request data",
        "data": None
    }

# truong hop từ chối file có phần mở rộng không thuộc .jpg, .jpeg, .png trước khi đưa dữ liệu vào model
def test_predict_unsupported_file_format():
    response = client.post(
        "/api/v1/predictions/",
        files={
            "file": ("document.txt", b"This is a text file", "text/plain")
        }
    )

    assert response.status_code == 400

    assert response.json() == {
        "status": "failed",
        "success": False,
        "message": "Unsupported image format",
        "data": None
    }


# truong hop gửi file tên fake.jpg nhưng nội dung bên trong không phải dữ liệu ảnh thực sự
def test_predict_invalid_image():
    response = client.post(
        "/api/v1/predictions/",
        files={
            "file": ("fake.jpg", b"This is not a real image", "image/jpeg")
        }
    )

    assert response.status_code == 400

    assert response.json() == {
        "status": "failed",
        "success": False,
        "message": "Invalid image file",
        "data": None
    }


# Kiểm thử ảnh vượt quá dung lượng cho phép
def test_predict_file_too_large():
    large_file = b"x" * (10 * 1024 * 1024 + 1)

    response = client.post(
        "/api/v1/predictions/",
        files={
            "file": ("large.jpg", large_file, "image/jpeg")
        }
    )

    assert response.status_code == 413

    assert response.json() == {
        "status": "failed",
        "success": False,
        "message": "Image file is too large (maximum 10 MB)",
        "data": None
    }


def test_predict_success():
    project_root = Path(__file__).resolve().parents[2]
    image_path = project_root / "tests" / "api" / "test_images" / "traffic_signs.png"

    with image_path.open("rb") as image_file:
        response = client.post(
            "/api/v1/predictions/",
            files={
                "file": (
                    "traffic_signs.png",
                    image_file,
                    "image/png"
                )
            }
        )

    assert response.status_code == 200

    body = response.json()

    assert body["status"] == "success"
    assert body["success"] is True
    assert body["message"] == "Prediction completed successfully"

    data = body["data"]

    assert data is not None
    assert data["images"]["original"].startswith("data:image/jpeg;base64,")
    assert data["images"]["annotated"].startswith("data:image/jpeg;base64,")

    assert data["image_size"]["width"] > 0
    assert data["image_size"]["height"] > 0

    assert data["total_detections"] == len(data["detections"])
    assert sum(data["class_counts"].values()) == data["total_detections"]



def test_predict_no_signs():
    project_root = Path(__file__).resolve().parents[2]
    image_path = project_root / "tests" / "api" / "test_images" / "no_signs.jpg"

    with image_path.open("rb") as image_file:
        response = client.post(
            "/api/v1/predictions/",
            files={
                "file": (
                    "no_signs.jpg",
                    image_file,
                    "image/jpeg"
                )
            }
        )

    assert response.status_code == 200

    body = response.json()

    assert body["status"] == "success"
    assert body["success"] is True

    data = body["data"]

    assert data["total_detections"] == 0
    assert data["detections"] == []
    assert data["class_counts"] == {}

    assert data["images"]["original"].startswith("data:image/jpeg;base64,")
    assert data["images"]["annotated"].startswith("data:image/jpeg;base64,")
