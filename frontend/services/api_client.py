
import requests

API_URL = "http://127.0.0.1:8000/api/v1/predictions/"


def predict_image(image_file):
    """
    Gửi ảnh đến FastAPI để nhận diện biển báo giao thông.
    """

    files = {
        "file": (
            image_file.name,
            image_file.getvalue(),
            image_file.type
        )
    }

    response = requests.post(
        API_URL,
        files=files,
        timeout=120
    )

    result = response.json()

    if not response.ok:
        message = result.get(
            "message",
            "Đã xảy ra lỗi khi nhận diện."
        )
        raise requests.exceptions.HTTPError(
            message,
            response=response
        )

    return result
