
from io import BytesIO

from fastapi import APIRouter, File, UploadFile
from fastapi.responses import JSONResponse
from PIL import Image, UnidentifiedImageError

from app.schemas.prediction import (
    PredictionResponse,
    PredictionData
)
from app.services.prediction_service import predict_image


router = APIRouter(
    prefix="/api/v1/predictions",
    tags=["Predictions"]
)


def error_response(status_code: int, message: str):
    return JSONResponse(
        status_code=status_code,
        content=PredictionResponse(
            status="failed",
            success=False,
            message=message,
            data=None
        ).model_dump()
    )


@router.post(
    "/",
    response_model=PredictionResponse
)
async def predict(file: UploadFile = File(...)):

    # 1. Kiểm tra phần mở rộng file
    allowed_extensions = {".jpg", ".jpeg", ".png"}

    filename = (file.filename or "").lower()

    if not any(filename.endswith(ext) for ext in allowed_extensions):
        await file.close()
        return error_response(
            400,
            "Unsupported image format"
        )

    # 2. Đọc và kiểm tra nội dung ảnh
    try:
        ''' 
        - Mỗi lần chỉ đọc tối đa 1 MB.
        - Nếu tổng dung lượng vượt 10 MB, dừng đọc ngay.
        - File hợp lệ vẫn được chuyển thành bytes để Pillow xử lý như trước.
        '''
        MAX_FILE_SIZE = 10 * 1024 * 1024  # 10 MB
        CHUNK_SIZE = 1024 * 1024  # 1 MB

        contents = bytearray()

        while True:
            chunk = await file.read(CHUNK_SIZE)

            if not chunk:
                break

            contents.extend(chunk)

            if len(contents) > MAX_FILE_SIZE:
                return error_response(
                    413,
                    "Image file is too large (maximum 10 MB)"
                )

        contents = bytes(contents)

        image = Image.open(BytesIO(contents))
        image.verify()

        image = Image.open(BytesIO(contents)).convert("RGB")

    except (UnidentifiedImageError, OSError, ValueError):
        return error_response(
            400,
            "Invalid image file"
        )

    finally:
        await file.close()

    # 3. Chạy model
    try:
        result = predict_image(image)

        return PredictionResponse(
            status="success",
            success=True,
            message="Prediction completed successfully",
            data=PredictionData(**result)
        )

    except Exception:
        return error_response(
            500,
            "Internal prediction error"
        )
