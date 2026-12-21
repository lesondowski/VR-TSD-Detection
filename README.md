# VR-TSD Detection

## Cài đặt môi trường notebook

File `requirements.txt` ở thư mục gốc liệt kê thư viện cho ba notebook hiện có:
`notebooks/Preprocessing.ipynb`, `notebooks/Resnet.ipynb` và `notebooks/Yolo_v26s.ipynb`.
Phần mô tả thiết kế bên dưới có nội dung từ giai đoạn đầu; phần cài đặt này dành cho các notebook deep learning hiện tại.

### Windows PowerShell

Chuẩn bị Python 3.11 hoặc 3.12. Chạy các lệnh sau tại thư mục gốc của repo:

```powershell
cd D:\AUDIT_CUA_LEE_JONG_SON\Tengroup\VR-TSD-Detection
py -3.12 -m venv .venv
.\.venv\Scripts\python.exe -m pip install --upgrade pip
```

Nếu cài Python 3.11, thay `py -3.12` bằng `py -3.11`.

Chọn bản PyTorch trước khi cài các thư viện còn lại. Với CPU:

```powershell
.\.venv\Scripts\python.exe -m pip install torch torchvision --index-url https://download.pytorch.org/whl/cpu
```

Với GPU NVIDIA, lấy lệnh cho Windows/Pip và phiên bản CUDA phù hợp từ
[bộ chọn cài đặt PyTorch](https://pytorch.org/get-started/locally/).
Dùng `.\.venv\Scripts\python.exe -m pip` thay cho `pip` trong lệnh đó.

Sau đó cài thư viện và đăng ký kernel:

```powershell
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe -m pip check
.\.venv\Scripts\python.exe -m ipykernel install --user --name vr-tsd --display-name "Python (VR-TSD)"
.\.venv\Scripts\python.exe -m jupyterlab
```

Trong JupyterLab hoặc VS Code, chọn kernel **Python (VR-TSD)**. Có thể kiểm tra PyTorch bằng:

```powershell
.\.venv\Scripts\python.exe -c "import torch, torchvision, ultralytics; print('Torch:', torch.__version__); print('TorchVision:', torchvision.__version__); print('Ultralytics:', ultralytics.__version__); print('CUDA available:', torch.cuda.is_available())"
```

### Chuẩn bị trước khi chạy notebook

- Đặt dataset trong `data/raw/`, kiểm tra `data.yaml` và sửa các đường dẫn dữ liệu, đầu ra theo máy đang dùng.
- Các notebook có đường dẫn `/content/...` và cell dành cho Google Colab; cần điều chỉnh hoặc bỏ qua các cell đó khi chạy local. Không cài `google.colab` để thay thế môi trường Colab.
- Khi dùng Roboflow, nhập API key bằng biến môi trường, ô nhập ẩn hoặc Colab Secrets; không ghi key vào Git.
- Trên môi trường local đã cài dependencies, bỏ qua cell cài package đầu notebook. Các lệnh `pip install train` và `pip install utils` cũ không tương ứng với module được import trong ba notebook, nên không cần chạy.
- `requirements.txt` phục vụ phân tích, huấn luyện và đánh giá; chưa bao gồm công cụ dựng báo cáo/slide hoặc frontend/API.

Danh sách chưa khóa phiên bản và chưa được kiểm chứng bằng một lượt cài sạch. Nó không tái tạo chính xác môi trường Colab của lần train đã lưu. Sau khi cài và chạy thành công, có thể lưu môi trường thực tế:

```powershell
.\.venv\Scripts\python.exe -m pip freeze > requirements-local.lock.txt
```

Tham khảo cách cài chính thức: [Ultralytics](https://docs.ultralytics.com/quickstart/) và [PyTorch](https://pytorch.org/get-started/locally/).

Dự án nhận diện biển báo giao thông Việt Nam trong ảnh bằng xử lý ảnh và machine learning cổ điển. Người dùng tải ảnh qua frontend; frontend gọi API để nhận danh sách biển báo và vị trí từng biển trong ảnh.

Training được thực hiện bằng Jupyter Notebook. Backend sử dụng các thành phần đã xuất sau training để dự đoán.

## Trạng thái hiện tại

Repo có cấu trúc thư mục, tài liệu và notebook phân tích dữ liệu `notebooks/preprocessing.ipynb`. Chưa có mã frontend, API, notebook training, dữ liệu hoặc model đã huấn luyện. Các luồng và endpoint bên dưới là thiết kế dự kiến; chưa thể chạy ứng dụng.

Notebook tự kiểm tra và cài các thư viện phân tích còn thiếu trên Colab. Chưa chốt framework hoặc thêm dependency cho ứng dụng frontend/API.

## Mục tiêu

- Nhận một ảnh đầu vào, hỗ trợ ảnh có nhiều biển báo hoặc không có biển báo.
- Xác định loại biển và khung bao của từng biển.
- Hiển thị ảnh có chú thích, danh sách biển và số lượng theo loại.
- Thử nghiệm HOG, đặc trưng màu HSV và các mô hình như Linear SVM, SVM RBF, Random Forest bằng notebook.
- Đánh giá riêng khả năng phân loại trên crop và khả năng phát hiện trên ảnh đầy đủ.

## Cấu trúc thư mục

```text
VR-TSD-Detection/
├── README.md
├── .gitignore
├── frontend/
│   ├── public/
│   │   └── assets/         # Tài nguyên tĩnh của giao diện
│   └── src/
│       ├── components/    # Thành phần giao diện dùng lại
│       ├── pages/         # Trang tải ảnh và xem kết quả
│       ├── services/      # Gọi API backend
│       └── styles/        # Định dạng giao diện
├── backend/
│   └── app/
│       ├── api/
│       │   └── routes/    # Endpoint kiểm tra dịch vụ và nhận diện ảnh
│       ├── core/          # Cấu hình, đường dẫn model và thiết lập ứng dụng
│       ├── schemas/       # Định nghĩa dữ liệu request/response
│       ├── services/      # Điều phối xử lý ảnh và trả kết quả
│       └── ml/            # Tìm vùng, tiền xử lý, đặc trưng và suy luận
├── notebooks/             # EDA, thử nghiệm, training và đánh giá
├── configs/               # Cấu hình dữ liệu, đặc trưng và thí nghiệm
├── data/
│   ├── raw/               # Dataset gốc: ảnh, nhãn và metadata tải về
│   ├── processed/         # Crop, đặc trưng và dữ liệu sau xử lý
│   └── splits/            # Manifest ảnh/nhóm nguồn của train, val, test
├── models/                # Model, bộ chuẩn hóa và ánh xạ nhãn đã xuất
├── reports/
│   ├── figures/           # Biểu đồ EDA, confusion matrix, ảnh minh họa
│   └── metrics/           # Kết quả phân loại, detection và tốc độ
├── docs/                  # Tài liệu dữ liệu, thiết kế và hợp đồng API
└── tests/
    ├── api/               # Kiểm tra API khi triển khai
    └── ml/                # Kiểm tra pipeline suy luận khi triển khai
```

Các thư mục rỗng có file `.gitkeep` để Git lưu được cấu trúc. Các chú thích trong cây mô tả trách nhiệm dự kiến, chưa phải chức năng đã triển khai.

## Luồng hệ thống dự kiến

```text
Frontend: tải ảnh
    → API: tiếp nhận ảnh
    → Sinh các vùng nghi có biển báo
    → Tiền xử lý và trích xuất đặc trưng
    → Model phân loại biển báo hoặc nền
    → Lọc kết quả và loại khung trùng bằng NMS
    → API: trả danh sách biển và tọa độ
    → Frontend: vẽ khung, hiển thị tên và số lượng
```

Backend chỉ phục vụ suy luận. Quá trình huấn luyện và đánh giá được thực hiện trong `notebooks/`.

## Tổ chức notebook

Notebook phân tích hiện có và các notebook dự kiến:

| Notebook dự kiến | Nội dung | Đầu ra |
|---|---|---|
| `preprocessing.ipynb` (đã có) | Audit toàn bộ bản export YOLO: ảnh, nhãn, lớp, bbox, split, chất lượng và ảnh trùng | CSV, JSON, Markdown, PNG và ZIP báo cáo |
| `02_preprocessing_features.ipynb` | Tạo crop, mẫu nền, trích xuất HOG và HSV | Dữ liệu xử lý và đặc trưng |
| `03_train_classical_models.ipynb` | Huấn luyện, so sánh và chọn cấu hình mô hình | Model và kết quả validation |
| `04_detection_evaluation_export.ipynb` | Ghép pipeline detection, đánh giá cuối và xuất model | Metrics, thành phần suy luận và metadata |

### Chạy phân tích trên Google Colab

1. Mở [Google Colab](https://colab.research.google.com/), chọn **File → Upload notebook** và tải `notebooks/preprocessing.ipynb` từ repo. Runtime CPU là đủ.
2. Trong cell cấu hình, chọn `DATA_SOURCE`: `zip` (mặc định), `folder` hoặc `roboflow`. Với Drive, bật `MOUNT_DRIVE` và điền đường dẫn thư mục hoặc ZIP.
3. Nếu tải trực tiếp từ Roboflow, giữ hoặc đổi workspace/project cho đúng, điền `RF_VERSION` theo bản đã Generate và thêm Colab Secret `ROBOFLOW_API_KEY`. Không ghi API key vào code. Link Annotate không thay cho một dataset version.
4. Chạy các cell từ trên xuống. Mọi ảnh và file nhãn trong bản export được quét; chỉ phần xem ảnh minh họa lấy mẫu. Notebook không chỉnh sửa dataset hoặc training model.
5. Xem `REPORT.md`, `summary.json`, `class_summary.csv`, `issues.csv`, các bảng ảnh trùng và hình trong `figures/`. Đặt `DOWNLOAD_REPORT=True` để tải ZIP báo cáo cuối phiên.

Mỗi lần chạy tạo thư mục báo cáo riêng dưới `OUTPUT_BASE` (mặc định `/content/vrtsd_reports`). Đổi sang đường dẫn Drive sau khi mount nếu cần giữ kết quả qua các phiên Colab. Khi đưa báo cáo về repo, có thể lưu bảng ở `reports/metrics/` và ảnh ở `reports/figures/`.

Notebook đọc số lớp từ `data.yaml`, phân biệt nhãn thiếu với nhãn rỗng và đánh dấu bbox sai. SHA-256 kiểm tra trùng file/pixel; pHash chỉ tìm ứng viên gần trùng cần duyệt lại. Không kết luận cùng video hoặc tự xóa ảnh từ kết quả pHash. Phạm vi phân tích là bản export cung cấp, có thể khác tổng ảnh ở workspace Annotate.

Quy ước khi triển khai:

- Chia tập theo ảnh gốc hoặc nhóm video trước khi tạo crop và augmentation.
- Chỉ fit bộ chuẩn hóa, PCA nếu dùng và mô hình trên dữ liệu train.
- Chọn cấu hình bằng validation; giữ test cho đánh giá cuối.
- Dùng cùng quy trình tiền xử lý và trích xuất đặc trưng giữa notebook và backend.
- Khi xuất model, lưu kèm bộ chuẩn hóa, ánh xạ nhãn, cấu hình đặc trưng, ngưỡng và phiên bản thư viện.
- Backend nạp các thành phần đã xuất từ `models/`; không chạy notebook trong request.

## Frontend và API

Frontend dự kiến có phần tải ảnh, xem trước ảnh, trạng thái xử lý, ảnh có khung nhận diện và danh sách kết quả. Mã gọi backend sẽ nằm trong `frontend/src/services/`.

Hợp đồng API ban đầu dự kiến:

| Phương thức | Endpoint | Vai trò |
|---|---|---|
| `GET` | `/api/v1/health` | Kiểm tra API và trạng thái sẵn sàng của model |
| `POST` | `/api/v1/predict` | Nhận một ảnh qua multipart/form-data, trường `image`; trả kết quả nhận diện |

Response nhận diện dự kiến gồm kích thước ảnh, tổng số biển, số lượng theo loại và danh sách detection. Mỗi detection gồm ID lớp, tên lớp, tên hiển thị, điểm dự đoán và bbox `[x_min, y_min, x_max, y_max]` theo pixel của ảnh đầu vào đã áp dụng hướng EXIF. Frontend phải hiển thị ảnh theo cùng quy ước hướng và quy đổi tọa độ khi thay đổi kích thước hiển thị.

Ảnh không phát hiện biển sẽ trả danh sách detection rỗng và tổng số bằng 0. Điểm SVM chưa hiệu chỉnh không được hiển thị như xác suất phần trăm.

Địa chỉ API, cấu hình CORS và đường dẫn model sẽ được cấu hình khi triển khai.

## Dataset

- Repository tham khảo: [VR-TSD Vietnamese Traffic Sign Recognition](https://github.com/LinhNhat07/VR-TSD-Vietnamese-Traffic-Sign-Recognition).
- Dataset: [VR-TSD trên Roboflow](https://universe.roboflow.com/vietnam-traffic-sign-recognition-benchmark/vr-tsd).
- Phiên bản khảo sát ban đầu dự kiến: [v2](https://universe.roboflow.com/vietnam-traffic-sign-recognition-benchmark/vr-tsd/dataset/2).

Chưa tải dataset. Khi tải về, giữ dữ liệu gốc trong `data/raw/`, ghi lại phiên bản và xác minh số lớp từ file cấu hình cùng nhãn thực tế. Không dùng cố định danh sách lớp của mã demo cho model mới.

`.gitignore` loại nội dung dữ liệu gốc, dữ liệu xử lý, model đã xuất và cache khỏi Git. File `.gitkeep` được giữ lại. Các manifest nhỏ trong `data/splits/`, cấu hình và kết quả báo cáo có thể được quản lý phiên bản; không đưa ảnh hoặc model lớn vào các thư mục này.

## Thứ tự triển khai tiếp theo

1. Tải và kiểm tra dataset; hoàn thành notebook EDA.
2. Chuẩn bị crop, đặc trưng và baseline phân loại.
3. Xây bước tìm vùng, đánh giá detection trên ảnh đầy đủ và xuất model.
4. Triển khai API suy luận.
5. Triển khai frontend và kết nối API.



## Khó Khăn và Bất Cập - Nhật Ký Lỗi:

1. Dataset có bbox với diện tích = 0
