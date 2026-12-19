# Nội dung slide — Nhận diện biển báo giao thông Việt Nam

Bản nội dung có thể chỉnh sửa, ngày 19/12/2026. Gồm 16 slide chính, ghi chú thuyết trình và tài liệu đối chiếu.

[Mở bản nháp Canva 16 slide](https://canva.link/w4x3yn719ir8yuz). Bản Canva dùng nội dung chính và các bảng; các hình/biểu đồ notebook được cung cấp riêng bên dưới để bạn chọn chèn khi chỉnh bố cục.

Chỉ phần **Nội dung trên slide** được dùng làm chữ chính trên Canva. Ghi chú, nguồn và bảng cấu hình chi tiết phục vụ người biên tập. Không dùng README làm nguồn. Không có nội dung API/UI.

Số thứ tự cell và output trong tài liệu tính từ **1**, bao gồm cả cell Markdown. Kết quả notebook là output đã lưu, chưa được chạy lại trong lần biên soạn này. Xem [bảng bằng chứng](SLIDE_EVIDENCE.md) để truy nguồn, cấu hình đầy đủ và các điểm chưa xác minh.

## Slide 01 — Nhận diện biển báo giao thông Việt Nam

### Nội dung trên slide

**Thử nghiệm YOLO và ResNet/Faster R-CNN trên bộ dữ liệu VR-TSD**

Khảo sát dữ liệu · Huấn luyện · Đánh giá · Lựa chọn mô hình

**Mô hình được chọn: VRSTDv26s_Best**

### Bố cục

Trang bìa, tiêu đề lớn bên trái; bên phải là sơ đồ ảnh → loại biển + bbox. Có thể dùng [gallery biển báo thật](slide_assets/eda_gallery_class_0.png), chú thích “Mẫu dữ liệu v1 — không phải kết quả dự đoán”. Không tự thêm tên nhóm, thành viên, trường hoặc môn học.

### Ghi chú thuyết trình

Báo cáo tập trung vào quá trình khảo sát VR-TSD, thử nghiệm các mô hình và lựa chọn checkpoint cuối. ResNet classifier nhận crop một biển; Faster R-CNN và YOLO thực hiện detection trên ảnh đầy đủ.

**Nguồn:** N2 cell 1; N3 cell 17, 19; U1, U2.

## Slide 02 — Bài toán và mục tiêu

### Nội dung trên slide

- Đầu vào: một ảnh có thể chứa không, một hoặc nhiều biển báo.
- Đầu ra detection: **loại biển, vị trí bbox và điểm dự đoán** của từng biển.
- Phân loại crop: xác định loại của một biển đã được cắt theo nhãn.
- Mục tiêu thử nghiệm: đánh giá các hướng mô hình và chọn mô hình phù hợp qua chỉ số cùng kiểm thử thực tế.

### Bố cục

Hai luồng ngang: “Crop một biển → ResNet-50 → Loại biển” và “Ảnh đầy đủ → Faster R-CNN / YOLO → Danh sách detection”. Dùng hình khối, không tạo ảnh dự đoán giả.

### Ghi chú thuyết trình

Hai tác vụ có đầu vào và cách đánh giá khác nhau. Accuracy của classifier không đại diện cho chất lượng tìm biển trên ảnh đầy đủ. Khả năng trả về 0/nhiều biển là thiết kế tác vụ detection, không phải cam kết mọi ảnh đều được dự đoán đúng.

**Nguồn:** N2 cell 1, 13, 22–23; U1.

## Slide 03 — VR-TSD và các phiên bản dữ liệu

### Nội dung trên slide

Các phiên bản đều thuộc cùng project VR-TSD trên Roboflow.

| Phiên bản | Vai trò và xử lý | Phạm vi quan sát được |
|---|---|---|
| v1 | Dữ liệu raw theo xác nhận của nhóm; dùng khảo sát | 8.078 ảnh, 58 lớp trong output EDA |
| v2 | Resize 512×512; dùng ResNet/Faster R-CNN | 56 lớp; 5.247 ảnh train, 1.615 ảnh validation |
| v4 | Bản xuất hiện trong trang thử nghiệm YOLOv8 | Trang recipe ghi có Resize; chưa có thống kê đầy đủ |
| v7 | Resize 640×640, xử lý tương phản và augmentation | 13.125 ảnh; 49 lớp |

**Nhóm đã lọc một số lớp không có ảnh hoặc chỉ có một ảnh.**

### Bố cục

Một khối “Project VR-TSD” nối đến bốn thẻ phiên bản. Không vẽ v1 → v2 → v4 → v7 như chuỗi biến đổi đã được chứng minh. Bảng có thể rút gọn chữ khi dựng.

### Ghi chú thuyết trình

Việc lọc lớp do nhóm xác nhận; chưa có danh sách lớp bị loại cho từng lần xuất. Split v1 và v2 khác nhau trong output; chưa có lịch sử chia tập để giải thích đầy đủ. Không gọi v2 là bản sao giữ nguyên toàn bộ ảnh/lớp/split của v1. Số ảnh v7 là số ảnh trong phiên bản export, không phải số cảnh chụp gốc độc lập.

**Nguồn:** N1 cell 7, 13; N2 cell 7, 15; N3 cell 6, 13, 19; A1, A3; U1, U3.

## Slide 04 — Khảo sát dữ liệu gốc v1

### Nội dung trên slide

| Train | Validation | Test | Tổng |
|---:|---:|---:|---:|
| 5.668 ảnh | 1.259 ảnh | 1.151 ảnh | **8.078 ảnh** |

- **58 lớp**, **13.045 bbox hợp lệ**.
- Phát hiện **6 lỗi nhãn**: 3 bbox vượt ảnh, 3 bbox có kích thước không hợp lệ.
- Khảo sát phân bố lớp, kích thước ảnh, hình học bbox và số biển mỗi ảnh.
- Có **130 ảnh bị gắn cờ có khả năng mờ**, **81 ảnh bị gắn cờ có khả năng thiếu sáng**.

### Bố cục

Ba thẻ số liệu và một biểu đồ. Ưu tiên [phân bố lớp](slide_assets/eda_class_distribution_1.png) hoặc [số biển mỗi ảnh](slide_assets/eda_signs_per_image.png). Các trang còn lại của phân bố lớp nằm trong thư mục tài nguyên.

### Ghi chú thuyết trình

Số ảnh mờ/tối đến từ ngưỡng sàng lọc, không phải kết luận ảnh chắc chắn lỗi. EDA báo không có ảnh trùng pixel; điều đó không loại trừ ảnh gần trùng hoặc các frame cùng cảnh. Sáu lỗi là số lỗi nhãn trong báo cáo, không phải sáu lớp lỗi. Thống kê ở slide này chỉ thuộc v1, không dùng làm thống kê training v7.

**Nguồn:** N1 cell 13, 15, 19–33.

## Slide 05 — Chuẩn bị dữ liệu cho từng nhánh

### Nội dung trên slide

**ResNet/Faster R-CNN — v2**

- Ảnh export 512×512.
- Classifier: crop theo bbox nhãn → pad về 224×224 → chuẩn hóa ImageNet.
- Detector: nhận ảnh đầy đủ; mô hình xử lý đầu vào ở kích thước 512.
- Baseline trong notebook không thêm augmentation.

**YOLO — v7**

- Fit với viền phản chiếu về 640×640; Histogram Equalization.
- Export có Blur ≤0,6 px và Motion Blur dài 10 px, góc 0°.
- 10.324 ảnh train / 1.598 validation / 1.203 test.
- Augmentation trong lúc training được ghi riêng với augmentation của export.

### Bố cục

Hai cột “Nhánh v2” và “Nhánh v7”; bên dưới chú thích “Lọc một số lớp quá ít/không có ảnh theo xác nhận của nhóm”.

### Ghi chú thuyết trình

Ảnh chi tiết v7 ghi Static Crop 0–100% theo cả hai chiều và “Outputs per training example: 2”. Không tự diễn giải thành gấp đôi toàn bộ dataset hoặc gấp đôi số cảnh gốc. Trong ResNet, pad 224 là bước xử lý crop trong code, khác với resize export 512. Không tự suy ra cùng preprocessing 512 cho mọi phiên bản.

**Nguồn:** N2 cell 1, 10–13; N3 cell 13, 19; A1; U3. Chi tiết trong [bảng cấu hình](SLIDE_EVIDENCE.md#cấu-hình-v7-từ-ảnh).

## Slide 06 — Danh mục các thử nghiệm

### Nội dung trên slide

| Mô hình / thử nghiệm | Tác vụ | Dữ liệu | Nguồn kết quả |
|---|---|---|---|
| ResNet-50 | Phân loại crop | v2 | Resnet.ipynb |
| Faster R-CNN–ResNet-50-FPN | Detection ảnh đầy đủ | v2 | Resnet.ipynb |
| YOLOv8 | Detection | v4 theo trang chi tiết | Ảnh Roboflow + xác nhận nhóm |
| VRSTD26m — YOLO26 Medium | Detection | v7 | Ảnh Roboflow |
| VRSTDv26s — YOLO26 Small | Detection | v7 | Yolo_v26s.ipynb |

**Checkpoint được chọn: VRSTDv26s_Best.**

### Bố cục

Bảng năm hàng; đánh dấu mô hình được chọn bằng màu nhấn, không dùng huy chương hay xếp hạng theo mAP.

### Ghi chú thuyết trình

VRSTDv26 và VRSTDv26s là cùng thử nghiệm theo xác nhận của nhóm. Tên chính thức model Medium là VRSTD26m. Trang tên YOLOv8 lại hiển thị Model Type YOLO26 Medium; kiến trúc YOLOv8 trong bảng theo xác nhận của nhóm, còn mâu thuẫn trên ảnh được giữ trong ghi chú nguồn. Không khẳng định đã sửa tầng kiến trúc nếu chưa có cấu hình kiến trúc; phần thay đổi nhìn thấy là cấu hình dữ liệu và training.

**Nguồn:** N2 cell 13, 17, 19; N3 cell 17, 19; A2–A5; U2.

## Slide 07 — Nhánh ResNet và Faster R-CNN

### Nội dung trên slide

**ResNet-50 classifier**

- Pretrained ImageNet; thay lớp fully connected theo số lớp dữ liệu.
- Fine-tune trên crop có bbox nhãn.
- Best checkpoint theo **macro-F1 validation**.

**Faster R-CNN–ResNet-50-FPN**

- Pretrained COCO; thay predictor theo số lớp và background.
- Phát hiện bbox và phân loại trên ảnh đầy đủ.
- Best checkpoint theo **mAP50 validation**.

**Cấu hình chung:** 10 epoch, AdamW, learning rate 0,0001, weight decay 0,0001. Batch classifier 16; detector 2.

### Bố cục

Hai luồng xử lý đặt song song và một thanh cấu hình chung. Không gộp ResNet classifier thành một detector độc lập.

### Ghi chú thuyết trình

Notebook huấn luyện hai model tuần tự. Detector dùng nhãn 0 cho background và dịch nhãn biển để phù hợp TorchVision, rồi lưu ánh xạ khi export. Classifier không có bước tự tìm bbox hoặc xác định crop nền. Chỉ trình bày mức kiến trúc mà code thể hiện.

**Nguồn:** N2 cell 11–19, đặc biệt helper ở cell 13.

## Slide 08 — Kết quả nhánh ResNet/Faster R-CNN

### Nội dung trên slide

**ResNet-50 — validation trên 3.008 crop**

| Accuracy | Macro precision | Macro recall | Macro-F1 |
|---:|---:|---:|---:|
| **86,93%** | 80,07% | 83,85% | **79,36%** |

Best epoch **3**; macro tính trên **54 lớp có nhãn validation**.

**Faster R-CNN — validation trên 1.615 ảnh**

| mAP50 | mAP50–95 | Precision | Recall |
|---:|---:|---:|---:|
| **71,46%** | **48,58%** | 73,50% | 68,32% |

Best epoch **9**; precision/recall tại score ≥0,5 và IoU ≥0,5.

### Bố cục

Hai bảng riêng, hoặc một bảng và hai biểu đồ nhỏ. Tài nguyên: [classifier history](slide_assets/resnet_classifier_history.png), [detector history](slide_assets/fasterrcnn_history.png).

### Ghi chú thuyết trình

Các số thuộc checkpoint best được nạp lại, không phải tự lấy epoch cuối. Macro-F1 classifier khác mAP detection về tác vụ, đơn vị mẫu và phép tổng hợp. Số 3.008 crop được xác định từ số bbox hợp lệ validation và cách dataset tạo một crop cho mỗi bbox. Cell test cuối đang tắt, chưa có kết quả test cuối trong notebook này.

**Nguồn:** N2 cell 13, 15, 17, 19, 21, 27. Bảng gốc chưa làm tròn nằm trong [bằng chứng](SLIDE_EVIDENCE.md#kết-quả-resnetfaster-r-cnn).

## Slide 09 — Thử nghiệm YOLOv8 ban đầu

### Nội dung trên slide

- Theo xác nhận của nhóm: thử nghiệm sử dụng **YOLOv8**.
- Trang chi tiết ghi input **640×640**, dataset **v4** có Resize.
- Recipe hiển thị Dynamic Crop cho lớp `102-cam-di-nguoc-chieu` và Grayscale.

**Kết quả Test Set trên trang Roboflow**

| mAP50 | Precision | Recall | F1 |
|---:|---:|---:|---:|
| **39,1%** | 29,8% | 41,7% | 34,8% |

### Bố cục

Một khối cấu hình và bốn thẻ chỉ số. Dùng ảnh trang chi tiết do nhóm cung cấp khi chỉnh Canva; giữ nhãn “Test Set”.

### Ghi chú thuyết trình

Ảnh đồ thị tên YOLOv8 cho thấy đường chỉ số cao hơn nhiều so với bảng test. Chưa đủ metadata để gán tên split cho đường đồ thị hoặc giải thích chênh lệch. Không kết luận từ đó rằng overfitting là nguyên nhân duy nhất. Trường Model Type trên ảnh chi tiết ghi YOLO26 Medium và URL có yolo26m; điều này khác xác nhận của nhóm. Nội dung slide theo tên/kiến trúc do nhóm xác nhận, còn số liệu gắn rõ với trang thử nghiệm đã gửi. Không đưa mAP50–95 ước lượng từ đồ thị vào bảng.

**Nguồn:** A2, A3; U2.

## Slide 10 — Thử nghiệm VRSTD26m

### Nội dung trên slide

**YOLO26 Medium · Input 640×640 · Dataset v7**

- Training Preprocessing: **None** trên trang recipe; dữ liệu v7 đã có tiền xử lý export.
- Horizontal flip **17%**; vertical flip tắt.
- Blur **2,8 px**, xác suất **20%**.
- Mosaic và grayscale: xác suất **20%**.
- Hyperparameters được trang recipe ghi **Default**.

### Bố cục

Thẻ model và bảng augmentation rút gọn. Chi tiết màu sắc/affine để trong ghi chú hoặc phụ lục biên tập.

### Ghi chú thuyết trình

Các thiết lập bổ sung trong ảnh: brightness ±20% với probability 20%; saturation 50%, hue 5°, grayscale 100% với probability 20%; affine scale 0,5, translate 0,1, shear/perspective/degrees 0, probability 20%. Không khẳng định tất cả probability đó tương đương trực tiếp các tham số hsv_h/hsv_s/hsv_v trong notebook Small. Không suy ra số epoch cấu hình từ điểm cuối đồ thị.

**Nguồn:** A4, A5. Bảng đầy đủ trong [bằng chứng](SLIDE_EVIDENCE.md#recipe-vrstd26m-từ-ảnh).

## Slide 11 — Kết quả VRSTD26m

### Nội dung trên slide

**Test Set**

| mAP50 | Precision | Recall | F1 |
|---:|---:|---:|---:|
| **91,8%** | **96,7%** | **88,0%** | **91,3%** |

**Validation Set:** bảng AP theo lớp hiển thị tổng **89,0%**.

Một số AP50 validation từ ảnh:

- `124b-cam-oto-quay-dau-xe`: **47,0%**.
- `103b-cam-oto-re-phai`: **64,0%**.
- `103c-cam-oto-re-trai`: **100,0%**.

**Kiểm thử ngoài dataset:** nhóm nhận thấy mô hình có dấu hiệu overfitting nhẹ.

### Bố cục

Bảng test đặt trên; thanh validation 89,0% và ba AP lớp đặt dưới. Gắn nhãn split ngay cạnh mỗi nhóm, không gộp vào một bảng không phân biệt.

### Ghi chú thuyết trình

Không dùng 91,8% và 89,0% để đo khoảng cách train–validation: đây là test và validation. AP lớp 100% không chứng minh lớp đó được học hoàn hảo vì ảnh không cho biết số mẫu hỗ trợ tương ứng. Nhận xét overfitting nhẹ do nhóm đưa ra sau khi thử một số ảnh ngoài dataset có cách chụp khác dữ liệu training; không phải kết luận suy ra riêng từ các chỉ số trên.

**Nguồn:** A4, A6, A7; U2, U3.

## Slide 12 — Huấn luyện VRSTDv26s trong notebook

### Nội dung trên slide

**YOLO26 Small · Dataset v7 · 100 epoch · 640×640**

- Khởi tạo bằng `yolo26s.pt`; pretrained và AMP bật.
- Batch tự động; `optimizer="auto"`.
- Flip ngang **17%**, mosaic **20%**; flip dọc tắt.
- Albumentations: **Blur 3×3, p=0,20**; **ToGray, p=0,20**.
- Log lưu: **10.324 ảnh train**, **1.598 ảnh validation**; GPU **Tesla T4**.

### Bố cục

Cấu hình bên trái; [đồ thị validation](slide_assets/yolo26s_validation_history.png) bên phải. Có thể thay bằng [đồ thị training losses](slide_assets/yolo26s_training_losses.png).

### Ghi chú thuyết trình

Code thực tế là Blur với kernel 3×3; không chép comment “2,8 px” thành tham số tương đương Roboflow. Log cho thấy optimizer tự chọn MuSGD, batch 25; code yêu cầu workers=16 nhưng log dùng 4 dataloader workers. Đây là thông tin thực chạy, không chỉnh notebook để ép khớp lời trình bày. Một cell khác có cấu hình 60 epoch/672 và cell export ONNX không có output hoàn thành; không gán chúng cho lần chạy 100 epoch này.

**Nguồn:** N3 cell 17–19, 21–22. Đồ thị dựng từ 100 hàng log đã lưu, không chạy lại training.

## Slide 13 — Checkpoint được chọn: VRSTDv26s_Best

### Nội dung trên slide

**Validation best checkpoint · 1.598 ảnh · 2.981 instances · 49 lớp**

| Precision | Recall | mAP50 | mAP50–95 |
|---:|---:|---:|---:|
| **94,5%** | **85,9%** | **89,2%** | **72,1%** |

- Nguồn log: `runs/detect/train-4/weights/best.pt`.
- Tên model cuối do nhóm chọn: **VRSTDv26s_Best**.
- Theo kiểm thử của nhóm trên một số ảnh ngoài dataset: **không có dấu hiệu overfitting**.

### Bố cục

Bốn thẻ chỉ số lớn, nhãn “Validation” nổi bật; chân slide ghi nguồn notebook và checkpoint. Không dùng nhãn “Test accuracy”.

### Ghi chú thuyết trình

Đây là block “Validating .../best.pt” sau khi training hoàn tất. Epoch 100 có mAP50 88,1% và mAP50–95 70,8%, khác kết quả best checkpoint. Không tự chọn epoch có mAP50 cao nhất rồi gọi đó là best.pt nếu thiếu quy tắc fitness đầy đủ. Tên VRSTDv26s_Best do nhóm xác nhận, chưa có file model cục bộ để kiểm tra hash hay chứng minh bản weights triển khai trùng checkpoint log. “Không có dấu hiệu overfitting” là nhận xét trong phạm vi kiểm thử định tính, không phải bảo đảm mọi phân bố ảnh.

**Nguồn:** N3 cell 19, block validation best.pt; U2, U3. [Log đã trích](slide_assets/yolo26s_best_validation.txt).

## Slide 14 — Tổng hợp kết quả các thử nghiệm

### Nội dung trên slide

**Các thử nghiệm detection — số liệu theo từng nguồn đánh giá**

| Mô hình | Dữ liệu | Split | mAP50 | mAP50–95 |
|---|---|---|---:|---:|
| Faster R-CNN–ResNet-50-FPN | v2 | Validation | 71,46% | 48,58% |
| YOLOv8 — theo xác nhận nhóm | v4 theo trang chi tiết | Test | 39,1% | Chưa cung cấp |
| VRSTD26m | v7 | Validation | 89,0% | Chưa có giá trị chính xác |
| VRSTD26m | v7 | Test | 91,8% | Chưa cung cấp |
| **VRSTDv26s_Best** | **v7** | **Validation** | **89,2%** | **72,1%** |

**ResNet-50 classifier:** accuracy 86,93%, macro-F1 79,36% trên crop validation v2; trình bày riêng với detection.

### Bố cục

Bảng tĩnh, không sắp xếp thành bảng xếp hạng và không vẽ cột mAP chung bỏ nhãn split. Hàng model được chọn có màu nhấn.

### Ghi chú thuyết trình

Các thử nghiệm khác dataset version, lớp, split và quy trình đánh giá. Ngay cả hai hàng validation v7 cũng chưa được xác minh cùng manifest ảnh, nhãn và phép tính của hai hệ thống. Chênh lệch mAP không chứng minh ưu thế riêng của kiến trúc hay tác dụng nhân quả của augmentation. Không so latency Cloud API trong ảnh với thời gian inference GPU trong notebook.

**Nguồn:** N2 cell 21; N3 cell 19; A3, A4, A7; U2.

## Slide 15 — Kiểm thử ngoài dataset và giới hạn

### Nội dung trên slide

**Cách kiểm thử của nhóm**

- Sử dụng một số ảnh ngoài dataset.
- Ảnh có cách chụp khác dữ liệu huấn luyện.
- Đánh giá định tính: **VRSTD26m có dấu hiệu overfitting nhẹ; VRSTDv26s_Best không có dấu hiệu overfitting trong các ảnh đã thử**.

**Các lớp cần theo dõi thêm ở VRSTDv26s_Best — validation**

| Lớp | Instances | Recall | AP50 |
|---|---:|---:|---:|
| 420 — bắt đầu khu đông dân cư | 105 | 30,8% | 34,2% |
| 421 — kết thúc khu đông dân cư | 60 | 31,7% | 35,7% |
| 423a — đường người đi bộ sang ngang | 305 | 10,2% | 30,4% |

### Bố cục

Hai khối: “Kiểm thử ngoài dataset” và “Kết quả từng lớp trên validation”. Không cần ảnh minh chứng theo yêu cầu của nhóm; không tạo ảnh thay thế bằng AI hoặc bbox giả.

### Ghi chú thuyết trình

Hai khối là hai nguồn bằng chứng riêng. Các chỉ số từng lớp đến từ validation notebook, không phải từ tập ảnh kiểm thử ngoài dataset. Chưa có số lượng ảnh kiểm thử chính xác, nhãn ground truth hoặc phép đo tổng hợp cho tập ngoài dataset; không nêu accuracy mới hay tỷ lệ giảm lỗi. Thay đổi cách chụp có thể làm thay đổi phân bố ảnh, nên kết luận được giới hạn theo phạm vi nhóm đã thử. Không tự thêm lỗi do mưa, đêm, che khuất, khoảng cách hay nguyên nhân nền ảnh khi chưa có quan sát.

**Nguồn:** U3; N3 cell 19, ba hàng per-class tương ứng.

## Slide 16 — Lựa chọn cuối cùng và kết luận

### Nội dung trên slide

**Mô hình được chọn: VRSTDv26s_Best**

- Đã khảo sát VR-TSD và thử nghiệm ResNet-50, Faster R-CNN cùng các nhánh YOLO.
- Checkpoint được chọn đạt **mAP50 89,2%**, **mAP50–95 72,1%** trên validation v7.
- Quyết định lựa chọn kết hợp chỉ số với kiểm thử ngoài dataset của nhóm.
- Theo đánh giá định tính của nhóm, model được chọn không có dấu hiệu overfitting trong các ảnh đã thử; VRSTD26m có dấu hiệu overfitting nhẹ.
- Hướng đánh giá tiếp theo đề xuất: đo trên cùng tập độc lập và theo dõi các lớp có recall thấp.

### Bố cục

Tên model ở trung tâm, hai chỉ số lớn và một câu lý do lựa chọn. Hướng tiếp theo đặt nhỏ ở chân slide, ghi rõ “Đề xuất”.

### Ghi chú thuyết trình

Không nói model được chọn có mAP cao nhất trên mọi phép đánh giá. Các kết quả test Roboflow và validation notebook không thay thế nhau. Chưa có kết quả test cuối cho Small trong notebook và chưa tái lập lần chạy này. Câu kết luận tập trung vào quyết định của nhóm và phạm vi bằng chứng hiện có.

**Nguồn:** N1; N2; N3; A3–A7; U2, U3.

## Tài nguyên và hướng dẫn chỉnh slide

- [Bằng chứng, nguồn và các cấu hình chi tiết](SLIDE_EVIDENCE.md).
- [Danh mục ảnh trích và hash nguồn](slide_assets/provenance.json).
- [YOLO: metrics 100 epoch](slide_assets/yolo26s_epoch_metrics.csv).
- [YOLO: kết quả best theo lớp](slide_assets/yolo26s_best_per_class.csv).
- [YOLO: block validation best.pt](slide_assets/yolo26s_best_validation.txt).
- [ResNet classifier: metrics 10 epoch](slide_assets/resnet_classifier_epoch_metrics.csv).
- [Faster R-CNN: metrics 10 epoch](slide_assets/fasterrcnn_epoch_metrics.csv).

Quy ước dựng Canva: 16:9; tiêu đề rõ; màu tím cho model được chọn, xanh cho thông tin dữ liệu; chữ nhỏ vẫn đọc được; luôn giữ nhãn version/split cạnh chỉ số. Ảnh EDA là dữ liệu/ground truth, không dùng làm hình dự đoán. Không tự thêm logo, tên người, số lượng ảnh kiểm thử hoặc kết quả còn thiếu.
