# VR-TSD Detection

Ứng dụng phát hiện và phân loại biển báo giao thông Việt Nam trong ảnh. Dự án gồm notebook thử nghiệm mô hình, API suy luận bằng FastAPI và giao diện Streamlit.

Người dùng tải ảnh lên, nhận ảnh có bounding box, tên lớp, độ tin cậy và thống kê số biển báo. API trả kết quả JSON để tích hợp với ứng dụng khác.

## Chức năng

- Nhận ảnh JPG, JPEG hoặc PNG, tối đa `10 × 1024 × 1024` byte.
- Phát hiện vị trí, phân loại và đếm biển báo theo từng lớp.
- Hiển thị ảnh đầu vào, ảnh có bounding box và bảng chi tiết kết quả.
- Tải ảnh kết quả dạng JPEG.
- Kiểm tra định dạng, nội dung ảnh và xử lý lỗi yêu cầu.

## Thành phần

| Thành phần | Công nghệ | Vai trò |
| --- | --- | --- |
| Backend | FastAPI, Ultralytics, Pillow | Kiểm tra ảnh, chạy YOLO và trả JSON |
| Frontend | Streamlit, Requests, pandas | Tải ảnh, gọi API và hiển thị kết quả |
| Notebook | PyTorch, torchvision, Ultralytics, Roboflow | Chuẩn bị dữ liệu, huấn luyện và đánh giá |
| Kiểm thử | pytest, FastAPI TestClient, HTTPX | Kiểm tra API và cấu trúc kết quả |

Luồng xử lý: **Ảnh → Streamlit → FastAPI → YOLO → JSON → hiển thị kết quả**.

## Cấu trúc chính

```text
VR-TSD-Detection/
├── backend/
│   ├── app/
│   │   ├── api/routes/prediction.py       # Endpoint nhận diện
│   │   ├── core/model_loader.py          # Cấu hình và nạp trọng số
│   │   ├── schemas/prediction.py         # Schema phản hồi
│   │   ├── services/prediction_service.py
│   │   └── main.py                      # Ứng dụng FastAPI
│   ├── pytest.ini
│   └── requirements.txt
├── frontend/
│   ├── components/result_display.py     # Hiển thị kết quả
│   ├── public/assets/style.css
│   ├── services/api_client.py           # Gọi backend
│   ├── app.py                           # Ứng dụng Streamlit
│   └── requirements.txt
├── notebooks/
│   ├── Preprocessing.ipynb
│   ├── Resnet.ipynb
│   └── Yolo_v26s.ipynb
├── data/
│   ├── raw/
│   ├── processed/
│   └── splits/
├── models/                              # Trọng số đặt cục bộ
├── tests/api/                           # Test API và ảnh đầu vào
└── requirements.txt                     # Thư viện cho notebook
```

## Cài đặt và chạy

Các lệnh dưới đây dành cho Windows PowerShell, bắt đầu tại thư mục gốc của repository. Chuẩn bị Python 3.11 hoặc 3.12; ví dụ sử dụng Python 3.12.

Backend và frontend dùng môi trường riêng vì requirements hiện yêu cầu hai phiên bản Pillow khác nhau: backend `13.0.0`, frontend `12.0.0`.

### 1. Chuẩn bị trọng số

Cấu hình hiện tại trong [model_loader.py](backend/app/core/model_loader.py) nạp `models/VRSTDRBF.pt`. Đặt trọng số YOLO tương ứng vào đường dẫn này trước khi chạy API.

Mô hình được chọn sau quá trình thử nghiệm là `VRSTDv26s_Best.pt`. Để dùng file này cho API, đặt trọng số vào `models/` và sửa:

```python
# backend/app/core/model_loader.py
MODEL_PATH = PROJECT_ROOT / "models" / "VRSTDv26s_Best.pt"
```

Trọng số trong `models/` không được theo dõi bằng Git, ngoại trừ `.gitkeep`; clone repository không tự cung cấp model. Backend nạp mô hình một lần khi import service và không khởi động được nếu thiếu file. Khởi động lại backend sau khi đổi trọng số hoặc cấu hình.

### 2. Backend

Chạy tại thư mục gốc:

```powershell
py -3.12 -m venv backend/.venv
./backend/.venv/Scripts/python.exe -m pip install --upgrade pip
./backend/.venv/Scripts/python.exe -m pip install -r backend/requirements.txt
./backend/.venv/Scripts/python.exe -m uvicorn app.main:app --app-dir backend --host 127.0.0.1 --port 8000
```

- Swagger UI: <http://127.0.0.1:8000/docs>
- Kiểm tra dịch vụ: <http://127.0.0.1:8000/api/v1/health>

### 3. Frontend

Mở terminal thứ hai tại thư mục gốc:

```powershell
py -3.12 -m venv frontend/.venv
./frontend/.venv/Scripts/python.exe -m pip install --upgrade pip
./frontend/.venv/Scripts/python.exe -m pip install -r frontend/requirements.txt
./frontend/.venv/Scripts/python.exe -m streamlit run frontend/app.py --server.port 8501
```

Truy cập <http://localhost:8501>, tải ảnh lên và chọn **Bắt đầu nhận diện**.

Frontend hiện gọi địa chỉ cố định `http://127.0.0.1:8000/api/v1/predictions/`, timeout 120 giây. Khi đổi địa chỉ hoặc cổng backend, sửa `API_URL` trong [api_client.py](frontend/services/api_client.py).

## API

| Phương thức | Đường dẫn | Chức năng |
| --- | --- | --- |
| `GET` | `/` | Trạng thái ứng dụng |
| `GET` | `/api/v1/health` | Kiểm tra dịch vụ |
| `POST` | `/api/v1/predictions/` | Nhận diện biển báo trong một ảnh |

### Gửi ảnh

Endpoint nhận `multipart/form-data`, trường bắt buộc có tên **`file`**. Khi backend đang chạy, gọi từ thư mục gốc:

```powershell
curl.exe -X POST "http://127.0.0.1:8000/api/v1/predictions/" -F "file=@tests/api/test_images/traffic_signs.png" -o prediction.json
```

Lệnh lưu phản hồi vào `prediction.json`. Phản hồi chứa hai ảnh Base64 nên có thể dài.

### Phản hồi

| Trường | Nội dung |
| --- | --- |
| `status` | `success` hoặc `failed` |
| `success` | Giá trị boolean |
| `message` | Thông báo xử lý |
| `data.images.original` | Ảnh đầu vào sau chuyển RGB và mã hóa JPEG, dạng Data URL Base64 |
| `data.images.annotated` | Ảnh có bounding box, dạng Data URL Base64 |
| `data.image_size` | `height`, `width` của ảnh đầu vào, đơn vị pixel |
| `data.total_detections` | Tổng số đối tượng được phát hiện |
| `data.class_counts` | Ánh xạ tên lớp sang số lượng |
| `data.detections` | Danh sách đối tượng, mỗi đối tượng có `class_id`, `class_name`, `confidence`, `bbox` |

`bbox` gồm `x1`, `y1`, `x2`, `y2`: tọa độ góc trên trái và góc dưới phải trên ảnh đầu vào, đơn vị pixel. `confidence` dùng thang 0–1; tên lớp lấy từ trọng số đang nạp.

Ngưỡng confidence hiện là `0.25`, đặt trong [prediction_service.py](backend/app/services/prediction_service.py). Khi không phát hiện biển báo, API vẫn trả HTTP `200`, `total_detections = 0`, `class_counts = {}` và `detections = []`.

### Mã lỗi

| HTTP | Trường hợp |
| --- | --- |
| `400` | Phần mở rộng không được hỗ trợ hoặc nội dung ảnh không hợp lệ |
| `413` | File vượt giới hạn dung lượng |
| `422` | Thiếu trường `file` hoặc dữ liệu yêu cầu không hợp lệ |
| `500` | Lỗi suy luận hoặc xử lý nội bộ |

Phản hồi lỗi dùng `status = "failed"`, `success = false`, `message` mô tả lỗi và `data = null`.

## Dữ liệu và huấn luyện

Dự án sử dụng bộ dữ liệu biển báo Việt Nam VR-TSD, tải và xử lý qua Roboflow. Các phiên bản có thể khác nhau về số lớp, số ảnh và cách chia tập; cần đối chiếu `data.yaml` của đúng bản xuất khi huấn luyện hoặc so sánh kết quả.

| Notebook | Nội dung |
| --- | --- |
| [Preprocessing.ipynb](notebooks/Preprocessing.ipynb) | Tải, khảo sát và kiểm tra dữ liệu |
| [Resnet.ipynb](notebooks/Resnet.ipynb) | ResNet-50 phân loại ảnh cắt; Faster R-CNN với backbone ResNet-50-FPN để phát hiện đối tượng |
| [Yolo_v26s.ipynb](notebooks/Yolo_v26s.ipynb) | Huấn luyện và đánh giá YOLO26s |

Cài môi trường notebook riêng tại thư mục gốc:

```powershell
py -3.12 -m venv .venv
./.venv/Scripts/python.exe -m pip install --upgrade pip
./.venv/Scripts/python.exe -m pip install -r requirements.txt
./.venv/Scripts/python.exe -m jupyterlab
```

`requirements.txt` ở gốc dành cho notebook, không thay thế hai file requirements của ứng dụng và chưa phải lockfile môi trường. Nếu huấn luyện bằng GPU, cần cài bản PyTorch/torchvision phù hợp với môi trường CUDA.

Trước khi chạy, kiểm tra cấu hình workspace/project/version Roboflow, thông tin xác thực, đường dẫn dataset và `data.yaml`. Notebook có cell dùng đường dẫn Colab/Kaggle (`/content`, `/kaggle`) và cấu hình CUDA; cần điều chỉnh theo môi trường thực tế trước khi chạy trên Windows. Không đưa khóa truy cập vào Git.

Dữ liệu trong `data/raw/`, `data/processed/` và trọng số trong `models/` được bỏ qua trong Git, ngoại trừ các file `.gitkeep`. Huấn luyện thực hiện trong notebook; backend nạp trọng số và chạy suy luận.

## Kiểm thử API

Sau khi cài backend và chuẩn bị trọng số, chạy từ thư mục gốc:

```powershell
cd backend
./.venv/Scripts/python.exe -m pytest ../tests/api -q
```

Các test hiện có kiểm tra health check, thiếu file, định dạng không được hỗ trợ, ảnh hỏng, file quá lớn, phản hồi nhận diện và ảnh không có biển báo. Test dùng `TestClient`, không cần khởi động Uvicorn riêng, nhưng vẫn nạp mô hình thật khi import ứng dụng. Kết quả kiểm thử suy luận phụ thuộc trọng số đang cấu hình.

## Xử lý lỗi thường gặp

- **Không tìm thấy model:** kiểm tra `MODEL_PATH` và file trọng số tương ứng.
- **Frontend không kết nối được:** bảo đảm backend đã chạy và `API_URL` trỏ đúng địa chỉ.
- **`No module named app`:** chạy Uvicorn tại thư mục gốc với `--app-dir backend` như hướng dẫn.
- **Xung đột thư viện:** dùng môi trường riêng cho backend, frontend và notebook.
- **Lỗi CUDA trong notebook:** kiểm tra GPU, bản PyTorch/torchvision và cấu hình `device` trong cell huấn luyện.
