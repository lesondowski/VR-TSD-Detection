# Bằng chứng và đối chiếu nội dung slide

Ngày biên soạn: 19/12/2026. Tài liệu này ghi nguồn cho [16 slide chính](SLIDE_CONTENT.md); không cần đưa toàn bộ phần này lên màn hình thuyết trình.

## Phạm vi

- Nguồn chính: ba notebook hiện có, output đã lưu, ảnh trong hội thoại và xác nhận trực tiếp của người thực hiện.
- Không đọc hoặc dùng README trong lần biên soạn này; không dùng thông tin cũ về học máy cổ điển.
- Không thực thi notebook, tải dataset hoặc train lại. Không xác minh model weights triển khai vì chưa có checkpoint trong thư mục models.
- Nội dung kiểm thử ngoài dataset là đánh giá định tính do người thực hiện cung cấp. Người thực hiện yêu cầu chỉ nêu cách thử và kết luận, không cần ảnh minh chứng.
- Các mô tả kỹ thuật được đối chiếu trực tiếp với code. Tiêu đề cell có thể khác code; ưu tiên code và log của lần chạy có kết quả.

## Danh mục nguồn

| Mã | Nguồn | Nội dung sử dụng |
|---|---|---|
| N1 | [Preprocessing.ipynb](../notebooks/Preprocessing.ipynb) | Cấu hình v1, bảng EDA, lỗi nhãn, các hình đã lưu |
| N2 | [Resnet.ipynb](../notebooks/Resnet.ipynb) | v2, audit train/validation, helper, training, validation best và export log |
| N3 | [Yolo_v26s.ipynb](../notebooks/Yolo_v26s.ipynb) | v7, YAML 49 lớp, cấu hình YOLO26s, log 100 epoch và validation best.pt |
| A1 | Ảnh Dataset Details v7 trong hội thoại | 13.125 ảnh, split, preprocessing, augmentation export |
| A2 | Ảnh đồ thị mang tiêu đề YOLOv8 | Đường diễn biến chỉ số/loss; chưa đủ metadata để chốt split và giá trị cuối chính xác |
| A3 | Ảnh chi tiết mang tiêu đề YOLOv8 | Test metrics, v4, recipe; trường Model Type lại ghi YOLO26 Medium |
| A4 | Ảnh tổng quan VRSTD26m | YOLO26 Medium, v7, test metrics và recipe |
| A5 | Ảnh recipe VRSTD26m mở rộng | Augmentation và Hyperparameters: Default |
| A6 | Ảnh Training Graphs VRSTD26m | Diễn biến đường học, không lấy giá trị cuối chính xác bằng ước lượng |
| A7 | Ảnh AP theo lớp VRSTD26m, tab Validation Set | Tổng 89,0% và các AP lớp nhìn thấy |
| U1 | Xác nhận phạm vi trong hội thoại | Bài nộp cuối; slide không cần API/UI; hướng chính YOLO và ResNet/Faster R-CNN; cùng project VR-TSD |
| U2 | Xác nhận tên model và lựa chọn trong hội thoại | VRSTDv26 = VRSTDv26s; Medium tên VRSTD26m; kiến trúc thử nghiệm YOLOv8; chọn VRSTDv26s_Best |
| U3 | Trả lời làm rõ khi biên soạn | Có lọc lớp không có ảnh/chỉ một ảnh; kiểm thử vài ảnh ngoài dataset có cách chụp khác; nhận xét Medium overfitting nhẹ, Small không có dấu hiệu; không cần ảnh minh chứng |

Các ảnh A1–A7 có trong hội thoại nhưng chưa có file ảnh cục bộ. Không tạo liên kết giả đến ảnh. File PNG trong slide_assets là ảnh trích từ notebook hoặc đồ thị dựng từ log notebook, không phải ảnh Roboflow trong hội thoại.

## Đối chiếu dữ liệu

| Nội dung | v1 — N1 | v2 — N2 | v7 — N3/A1 |
|---|---:|---:|---:|
| Số lớp trong output | 58 | 56 | 49 |
| Ảnh train | 5.668 | 5.247 | 10.324 |
| Ảnh validation | 1.259 | 1.615 | 1.598 |
| Ảnh test | 1.151 | Chưa audit trong output | 1.203 theo A1 |
| Tổng ảnh | 8.078 | Chưa đủ số liệu tổng | 13.125 theo A1 |
| Bbox hợp lệ | 13.045 trên ba split | Train 9.739; validation 3.008 | Validation log 2.981 instances |

Nguồn cụ thể: N1 cell 13 (split, bảng 58 lớp), cell 15 (bbox/lỗi); N2 cell 15 (audit và bảng class_id 0–55); N3 cell 13 (YAML nc=49), cell 19 (train/val); A1 (tổng và test).

U3 xác nhận lọc một số lớp không có ảnh hoặc chỉ có một ảnh. Chưa có changelog lớp và split cho từng version. Không tự đưa ra tên lớp bị loại, số ảnh nguồn độc lập hoặc lý do thay đổi split. v4 chỉ có thông tin trên trang A3; không suy ra thống kê v4 từ v1/v2/v7.

### Cấu hình v7 từ ảnh

| Mục | A1 hiển thị |
|---|---|
| Static Crop | 0–100% Horizontal Region; 0–100% Vertical Region |
| Resize | Fit (reflect edges), 640×640 |
| Auto-Adjust Contrast | Using Histogram Equalization |
| Outputs per training example | 2 |
| Blur | Up to 0,6 px |
| Motion Blur | Length 10 px, Angle 0°, Frames 1 |

Thông tin này thuộc export; không gộp vào online augmentation. Không tự tính số ảnh gốc bằng cách chia tổng cho 2.

## Kết quả ResNet/Faster R-CNN

N2 cell 21 là lần gọi `.val(split='val')` sau khi train đã nạp lại best checkpoint. Cell 27 có `RUN_FINAL_TEST=False` và không có output test cuối.

| ResNet-50 classifier | Giá trị lưu |
|---|---:|
| Best epoch — N2 cell 17 | 3 |
| Accuracy | 0,869348 |
| Macro precision | 0,800667 |
| Macro recall | 0,838465 |
| Macro-F1 | 0,793577 |
| Validation loss | 0,522509 |
| Lớp có GT dùng tính macro | 54 |

Helper cell 13 tạo một crop cho mỗi bbox hợp lệ; audit validation có 3.008 bbox nên tương ứng 3.008 crop. Macro chỉ trung bình trên lớp có GT, khác số lớp YAML 56.

| Faster R-CNN–ResNet-50-FPN | Giá trị lưu |
|---|---:|
| Best epoch — N2 cell 19 | 9 |
| mAP50 | 0,714588 |
| mAP50–95 | 0,485767 |
| Precision | 0,734979 |
| Recall | 0,683178 |
| Macro-F1 | 0,652080 |
| TP / FP / GT | 2.055 / 741 / 3.008 |
| Số ảnh | 1.615 |
| Score threshold cho P/R/F1 | 0,5 |

Helper cell 13: mAP qua pycocotools COCOeval; detector score threshold nội bộ 0,001 và tối đa 100 detections/ảnh. P/R/F1 dùng score≥0,5, ghép cùng lớp tại IoU≥0,5. Không đổi macro-F1 thành F1 tổng hợp hoặc so ngưỡng này với ngưỡng Roboflow chưa công bố trong ảnh.

### Cấu hình nhánh ResNet

- N2 cell 11: expected export 512; classifier depth 50; seed 42; device cuda; workers 0.
- N2 cell 13: crop pad 224; normalize ImageNet; classifier pretrained ImageNet; detector pretrained COCO, min_size=max_size=512, thay predictor theo K+1 lớp.
- N2 cell 17: classifier 10 epoch, batch 16, lr=0,0001, weight_decay=0,0001.
- N2 cell 19: detector 10 epoch, batch 2, cùng lr/weight_decay, score_threshold=0,5.
- Optimizer trong helper: AdamW; best classifier theo macro-F1, best detector theo mAP50; nạp lại best sau train.

## Recipe VRSTD26m từ ảnh

| Mục | A4/A5 hiển thị |
|---|---|
| Model Type | YOLO26 Object Detection (Medium) |
| Input | 640×640 |
| Dataset | v7 |
| Training Preprocessing | None |
| Flip | Probability 17%; horizontal true; vertical false |
| Brightness | Darken/brighten true; percent 20; probability 20% |
| Blur | 2,8 px; probability 20% |
| Mosaic | Expanded canvas true; probability 20% |
| Saturation | Percent 50; probability 20% |
| Hue | Degrees 5; probability 20% |
| Grayscale | Percent 100; probability 20% |
| Affine | Probability 20%; scale 0,5; translate 0,1; shear/perspective/degrees 0 |
| Hyperparameters | Default |

Chỉ các thay đổi cấu hình nhìn thấy được mới được mô tả. Chưa có file kiến trúc custom để xác minh việc chỉnh tầng, số kênh hoặc backbone.

## Kết quả Roboflow từ ảnh

| Trang thử nghiệm | Split hiển thị | mAP50 | Precision | Recall | F1 |
|---|---|---:|---:|---:|---:|
| YOLOv8 — A3 | Test Set | 39,1% | 29,8% | 41,7% | 34,8% |
| VRSTD26m — A4 | Test Set | 91,8% | 96,7% | 88,0% | 91,3% |
| VRSTD26m — A7 | Validation Set | 89,0% | Chưa cung cấp | Chưa cung cấp | Chưa cung cấp |

Mâu thuẫn A3: tên trang YOLOv8 nhưng Model Type ghi YOLO26 Medium, URL chứa yolo26m và dataset v4. U2 xác nhận kiến trúc YOLOv8. Slide dùng xác nhận đó và ghi rõ nguồn metrics là trang A3; không che mất mâu thuẫn trong ghi chú biên tập.

A2/A6 là đồ thị, không đủ để lấy các số cuối chính xác hoặc khẳng định split/evaluator của đường mAP. Chênh lệch giữa A2 và bảng A3 không tự chứng minh overfitting. Không xếp ảnh đồ thị vào cùng lần chạy notebook khi thiếu run metadata.

## Kết quả YOLO26s và checkpoint cuối

### Cấu hình lần chạy có output

N3 cell 17 khởi tạo `YOLO("yolo26s.pt")`; cell 18 định nghĩa Albumentations; cell 19 gọi train và lưu log.

| Mục | Code / log |
|---|---|
| Epoch / image size | 100 / 640 |
| Batch | Code -1 (auto); log chọn 25 |
| Optimizer | Code auto; log MuSGD(lr=0,01, momentum=0,9) |
| Pretrained / AMP | True / True |
| Workers | Code 16; log 4 dataloader workers |
| GPU | Tesla T4 |
| Train / validation | 10.324 / 1.598 ảnh |
| Geometric | degrees 0; translate 0,1; scale 0,5; shear 0; perspective 0 |
| Flip | fliplr 0,17; flipud 0 |
| Mosaic | 0,20; close_mosaic 0 |
| HSV | hsv_h 5/180; hsv_s 0,50; hsv_v 0,20 |
| Blur | A.Blur(blur_limit=(3,3), p=0,20) |
| Grayscale | A.ToGray(p=0,20) |
| Save / validation | save=True; save_period=10; val=True; plots=True |
| Thời gian training | Log: 100 epochs completed in 4.786 hours |
| Log directory | /kaggle/working/runs/detect/train-4 |

Comment “approximately 2.8 px” không thay thế tham số kernel 3×3 trong code. Log training có box_loss/cls_loss/l1_loss, không có chuỗi validation loss; không dựng đường validation loss để chứng minh không overfitting.

### Checkpoint best và epoch cuối

| Block trong N3 cell 19 | Precision | Recall | mAP50 | mAP50–95 |
|---|---:|---:|---:|---:|
| Epoch 100 | 0,943 | 0,843 | 0,881 | 0,708 |
| Validating .../train-4/weights/best.pt | **0,945** | **0,859** | **0,892** | **0,721** |

Best validation block có 1.598 ảnh, 2.981 instances, YAML 49 lớp. U2 xác nhận tên cuối VRSTDv26s_Best. Chưa có model file local để xác minh bản deployed với checkpoint log bằng hash.

Các cell khác: N3 cell 21 có một lệnh train 60 epoch/672 nhưng không có output; cell 22 export ONNX từ `runs/detect/train/weights/last.pt`, khác đường `train-4/weights/best.pt`, và không có output export hoàn thành. Không ghi rằng VRSTDv26s_Best đã export ONNX thành công.

Tiêu đề Markdown N3 cell 14–16 nhắc YOLOv8/YOLO11/Segmentation; code và log của lần chạy cho thấy YOLO26s, task detect. Slide theo code/log, không theo các tiêu đề đó.

## Kiểm thử ngoài dataset và lựa chọn

U3: kiểm thử vài ảnh ngoài dataset, cách chụp khác dữ liệu huấn luyện; không yêu cầu bằng chứng ảnh trong slide. U2/U3: chọn VRSTDv26s_Best vì qua kiểm thử model này không có dấu hiệu overfitting, còn VRSTD26m có dấu hiệu overfitting nhẹ.

Cách diễn đạt được dùng: **“Theo kiểm thử định tính của nhóm trên một số ảnh ngoài dataset...”**. Không thêm số lượng ảnh chính xác, tên tập, accuracy ngoài dataset, kiểm định thống kê hoặc khẳng định model không bao giờ overfit. Đây là nhận xét do người thực hiện cung cấp, không phải kết luận độc lập tái lập từ notebook.

Slide 15 bổ sung ba hàng per-class validation từ N3 để chỉ ra giới hạn còn tồn tại; không gán ba hàng đó cho phép kiểm thử ngoài dataset.

## Nguyên tắc đọc bảng tổng hợp

- Accuracy crop và mAP detection là hai tác vụ khác nhau.
- Test Roboflow và validation notebook không phải cùng split.
- v2/v4/v7 không mặc nhiên cùng ảnh, nhãn, lớp hoặc preprocessing.
- Cùng nhãn version v7 chưa chứng minh cùng manifest và cùng phép đánh giá Roboflow/Ultralytics.
- P/R/F1 từ Roboflow chưa có đầy đủ threshold/matching trong ảnh; không gán ngưỡng của helper ResNet cho Roboflow.
- Latency Cloud API không so trực tiếp với thời gian inference trên Tesla T4. Slide không dùng các số latency để biện minh lựa chọn.
- Số mAP trống được ghi “chưa cung cấp”, không điền 0 hoặc ước lượng từ đường đồ thị.

## Tài nguyên đã chuẩn bị

12 PNG trích nguyên từ output notebook; hai PNG dựng từ 100 hàng log YOLO; ba CSV history; một CSV per-class; một TXT best-validation. Hash notebook và nguồn cell/output nằm trong [provenance.json](slide_assets/provenance.json).

Đồ thị YOLO dùng giá trị được in trong log, chỉ đổi metric sang phần trăm; không nội suy thêm epoch. Không tạo ảnh dataset hay ảnh dự đoán bằng AI. Các ảnh EDA có nhãn thật/crop minh họa không phải kết quả model.

## Rà soát bản Canva

[Bản nháp Canva](https://canva.link/w4x3yn719ir8yuz) gồm 16 trang, mỗi trang 1920×1080. Đã đọc lại chữ của cả 16 trang và đối chiếu tên model, số liệu chính, nhãn dataset/split với nội dung nguồn. Đã xem preview các trang 1, 8, 13, 14, 15, 16 để kiểm tra bố cục các trang bìa, kết quả, tổng hợp và kết luận.

Bản Canva dùng bảng, thẻ số liệu và hình khối; chưa chèn các PNG notebook hoặc ảnh Roboflow trong hội thoại. Nội dung đầy đủ cùng ghi chú thuyết trình nằm trong SLIDE_CONTENT.md. Preview cục bộ chỉ là ảnh xem nhanh của thiết kế, không phải ảnh dataset hoặc kết quả dự đoán.
