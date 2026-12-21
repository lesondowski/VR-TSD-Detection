
from fastapi import FastAPI, Request
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
from starlette.exceptions import HTTPException as StarletteHTTPException

from app.api.routes.prediction import router as prediction_router


app = FastAPI(
    title="VR-TSD Detection API",
    description="API for Vietnamese traffic sign detection",
    version="1.0.0"
)


# Đăng ký Prediction Router
app.include_router(prediction_router)


# Xử lý lỗi HTTP
@app.exception_handler(StarletteHTTPException)
async def http_exception_handler(
    request: Request,
    exc: StarletteHTTPException
):
    return JSONResponse(
        status_code=exc.status_code,
        content={
            "status": "failed",
            "success": False,
            "message": str(exc.detail),
            "data": None
        }
    )


# Xử lý lỗi dữ liệu đầu vào
@app.exception_handler(RequestValidationError)
async def validation_exception_handler(
    request: Request,
    exc: RequestValidationError
):
    return JSONResponse(
        status_code=422,
        content={
            "status": "failed",
            "success": False,
            "message": "Invalid request data",
            "data": None
        }
    )


# Xử lý lỗi ngoài dự kiến
@app.exception_handler(Exception)
async def general_exception_handler(
    request: Request,
    exc: Exception
):
    return JSONResponse(
        status_code=500,
        content={
            "status": "failed",
            "success": False,
            "message": "Internal server error",
            "data": None
        }
    )


@app.get("/")
async def root():
    return {
        "status": "success",
        "success": True,
        "message": "VR-TSD Detection API is running",
        "data": None
    }


@app.get("/api/v1/health")
async def health_check():
    return {
        "status": "success",
        "success": True,
        "message": "Service is healthy",
        "data": None
    }
