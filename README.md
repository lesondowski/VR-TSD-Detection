# VR-TSD Detection

Dự án nhận diện biển báo giao thông Việt Nam trong ảnh bằng xử lý ảnh và machine learning cổ điển. Người dùng tải ảnh qua frontend; frontend gọi API để nhận danh sách biển báo và vị trí từng biển trong ảnh.

Training được thực hiện bằng Jupyter Notebook. Backend sử dụng các thành phần đã xuất sau training để dự đoán.

## Trạng thái hiện tại

Repo mới có cấu trúc thư mục và tài liệu. Chưa có mã frontend, API, notebook training, dữ liệu hoặc model đã huấn luyện. Các luồng và endpoint bên dưới là thiết kế dự kiến; chưa thể chạy ứng dụng.

Chưa thêm dependency hoặc chốt framework frontend/API ở giai đoạn này.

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

Các notebook sau sẽ được tạo khi bắt đầu triển khai; hiện chưa có trong repo:

| Notebook dự kiến | Nội dung | Đầu ra |
|---|---|---|
| `01_dataset_audit_eda.ipynb` | Kiểm tra nhãn, phân bố lớp, bbox, ảnh trùng và split | Biểu đồ, báo cáo dữ liệu, manifest split |
| `02_preprocessing_features.ipynb` | Tạo crop, mẫu nền, trích xuất HOG và HSV | Dữ liệu xử lý và đặc trưng |
| `03_train_classical_models.ipynb` | Huấn luyện, so sánh và chọn cấu hình mô hình | Model và kết quả validation |
| `04_detection_evaluation_export.ipynb` | Ghép pipeline detection, đánh giá cuối và xuất model | Metrics, thành phần suy luận và metadata |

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
