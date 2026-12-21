"""Rebuild the presentation from reviewed Canva content and saved notebook evidence.

Produces an editable PowerPoint, a PDF preview, HTML import package and slide copy.
The original Canva design and report documents are not modified by this script.
"""
from __future__ import annotations
import base64
import hashlib
import html
import json
import shutil
import zipfile
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib import font_manager
import pandas as pd
import pymupdf
from PIL import Image, ImageDraw
from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_SHAPE
from pptx.util import Inches, Pt

ROOT = Path(__file__).resolve().parents[1]
ASSET = ROOT / "docs/slide_assets/revision_2026-12-21"
FONTS = ASSET / "fonts"
DATA = ROOT / "docs/report_assets"
OUT = ROOT / "reports/slide_revised_2026-12-21"
OUT.mkdir(parents=True, exist_ok=True)
NAVY, PURPLE, MUTED = "#14213d", "#6a2bd9", "#4a5568"
LIGHT, LAVENDER = "#f4f6fa", "#f1ecfb"
font_paths = {"body": FONTS / "Montserrat-Regular.ttf", "bold": FONTS / "Montserrat-Bold.ttf", "title": FONTS / "Anton-Regular.ttf"}
fonts = {name: pymupdf.Font(fontfile=str(path)) for name, path in font_paths.items()}
slides = []


def wrapped(text, width, size, style):
    result = []
    for paragraph in str(text).split("\n"):
        words, line = paragraph.split(), ""
        for word in words:
            trial = (line + " " + word).strip()
            if line and fonts[style].text_length(trial, fontsize=size / 2) > width / 2:
                result.append(line)
                line = word
            else:
                line = trial
        result.append(line)
    return result


def slide(title, label, seconds=0, notes="", source=""):
    s = {"title": title, "label": label, "seconds": seconds, "notes": notes, "source": source, "objects": []}
    slides.append(s)
    text(s, label, 120, 56, 1680, 30, 22, PURPLE, "bold")
    text(s, title, 120, 112, 1680, 100, 62, NAVY, "title")
    if source:
        text(s, source, 120, 1005, 1430, 36, 19, MUTED)
    text(s, f"{len(slides)} / 13" if len(slides) <= 13 else f"Phụ lục {len(slides) - 13}", 1600, 1010, 220, 32, 20, MUTED)
    return s


def text(s, value, x, y, w, h, size=30, color=NAVY, style="body", align="left"):
    lines = wrapped(value, w, size, style)
    if len(lines) * size * 1.23 > h + 4:
        raise ValueError(f"Text overflow on slide {len(slides)}: {value[:85]} ({len(lines)} lines in {h}px)")
    s["objects"].append({"kind": "text", "text": "\n".join(lines), "x": x, "y": y, "w": w, "h": h,
                         "size": size, "color": color, "style": style, "align": align})


def rect(s, x, y, w, h, fill=LIGHT, radius=True):
    s["objects"].append({"kind": "rect", "x": x, "y": y, "w": w, "h": h, "fill": fill, "radius": radius})


def card(s, title, body, x, y, w, h, fill=LIGHT, size=29):
    rect(s, x, y, w, h, fill)
    text(s, title, x + 32, y + 28, w - 64, 82, 32, NAVY, "bold")
    text(s, body, x + 32, y + 111, w - 64, h - 135, size)


def banner(s, value, y=850, h=110, fill=LAVENDER, size=28):
    rect(s, 120, y, 1680, h, fill)
    text(s, value, 150, y + 22, 1620, h - 30, size)


def table(s, rows, x, y, widths, row_heights=64, size=25, highlight=None):
    row_heights = [row_heights] * len(rows) if isinstance(row_heights, (float, int)) else row_heights
    for r, row in enumerate(rows):
        left, height = x, row_heights[r]
        for value, width in zip(row, widths):
            fill = NAVY if r == 0 else LAVENDER if r == highlight else LIGHT if r % 2 == 0 else "#ffffff"
            rect(s, left, y, width, height, fill, radius=False)
            text(s, value, left + 17, y + 13, width - 34, height - 18, size,
                 "#ffffff" if r == 0 else PURPLE if r == highlight else NAVY, "bold" if r in (0, highlight) else "body")
            left += width
        y += height


def image(s, path, x, y, w, h):
    path = Path(path)
    with Image.open(path) as im:
        iw, ih = im.size
    scale = min(w / iw, h / ih)
    sw, sh = iw * scale, ih * scale
    s["objects"].append({"kind": "image", "path": str(path), "x": x + (w - sw) / 2,
                         "y": y + (h - sh) / 2, "w": sw, "h": sh})


def charts():
    for path in font_paths.values():
        font_manager.fontManager.addfont(str(path))
    plt.rcParams.update({"font.family": "Montserrat", "font.size": 14, "axes.spines.top": False,
                         "axes.spines.right": False, "text.color": NAVY, "axes.labelcolor": NAVY})
    history = pd.read_csv(DATA / "yolo26s_history.csv")
    for name, title, columns, ylabel in [
        ("small_validation.png", "Validation · cùng một lần chạy", [("val_map50", "mAP50", PURPLE), ("val_map50_95", "mAP50–95", "#287b9f")], "%"),
        ("small_train_loss.png", "Training · classification loss", [("train_cls_loss", "Train cls loss", PURPLE)], "Loss"),
    ]:
        fig, ax = plt.subplots(figsize=(8.2, 4.8))
        for col, label, color in columns:
            ax.plot(history.epoch, history[col] * (100 if ylabel == "%" else 1), label=label, color=color, lw=2.4)
        ax.set(xlabel="Epoch", ylabel=ylabel, title=title, xlim=(1, 100))
        ax.grid(alpha=.17)
        if ylabel == "%":
            ax.set_ylim(0, 100)
        ax.legend(loc="lower right" if ylabel == "%" else "upper right", frameon=False)
        fig.tight_layout()
        fig.savefig(ASSET / name, dpi=180, facecolor="white")
        plt.close(fig)
    per_class = pd.read_csv(DATA / "yolo26s_per_class.csv").nsmallest(3, "AP50")
    fig, ax = plt.subplots(figsize=(9.0, 4.2))
    labels = ["423a · Người đi bộ sang ngang", "420 · Bắt đầu khu đông dân cư", "421 · Kết thúc khu đông dân cư"]
    bars = ax.barh(labels, per_class.AP50 * 100, color=PURPLE, height=.5)
    ax.bar_label(bars, labels=[f"{x * 100:.1f}%" for x in per_class.AP50], padding=7, fontsize=14)
    ax.invert_yaxis()
    ax.set(xlim=(0, 60), xlabel="AP50 (%)", title="Ba lớp AP50 thấp nhất · validation")
    ax.grid(axis="x", alpha=.15)
    ax.set_axisbelow(True)
    fig.tight_layout()
    fig.savefig(ASSET / "small_weak_classes.png", dpi=180, facecolor="white")
    plt.close(fig)


def content():
    # Main slides: the agreed 900-second talk.
    s = slide("Nhận diện biển báo giao thông Việt Nam", "BÁO CÁO CUỐI KỲ · NHÓM 11", 60,
              "Giới thiệu bài toán: ảnh có thể chứa 0, 1 hoặc nhiều biển. Đầu ra gồm lớp, bbox và điểm dự đoán. Bối cảnh: biển nhỏ, mờ, che khuất hoặc thiếu sáng. Nêu mục tiêu detection ảnh tĩnh, chưa cam kết thời gian thực. MSSV Lê Hồng Sơn được giữ theo slide Canva; PDF trước ghi khác, cần nhóm xác nhận.", "Nguồn: bộ slide Canva hiện tại; thông tin thành viên giữ theo trang bìa")
    s["background"] = "#101c33"
    s["objects"] = []
    text(s, "BÁO CÁO CUỐI KỲ · PHÂN TÍCH VÀ NHẬN DẠNG MẪU", 120, 72, 1680, 45, 24, "#bda7ef", "bold")
    text(s, "Nhận diện biển báo giao\nthông Việt Nam", 120, 170, 1680, 255, 104, "#ffffff", "title")
    rect(s, 120, 480, 1680, 95, PURPLE)
    text(s, "NHÓM 11 · ẢNH → LOẠI BIỂN + BBOX + ĐIỂM DỰ ĐOÁN", 155, 510, 1600, 42, 31, "#ffffff", "bold")
    for i, (name, student_id) in enumerate([("Nguyễn Phong Vũ", "3121410579"), ("Lê Hồng Sơn", "3121410423"), ("Nguyễn Phùng Đức Phổ", "3123410265")]):
        y = 640 + i * 90
        rect(s, 120, y, 1680, 67, "#1d2e52")
        text(s, str(i + 1), 155, y + 15, 80, 40, 27, "#ffffff", "bold")
        text(s, name, 290, y + 15, 850, 40, 28, "#ffffff", "bold")
        text(s, student_id, 1370, y + 15, 380, 40, 28, "#ffffff", "bold")
    text(s, "Bối cảnh: biển nhỏ, mờ, che khuất hoặc thiếu sáng trong ảnh giao thông.", 120, 942, 1680, 55, 25, "#c4b4e3")

    s = slide("Demo sản phẩm và endpoint chính", "BÀI TOÁN → SẢN PHẨM", 120,
              "Demo trực tiếp ứng dụng, sau đó gửi cùng ảnh bằng Postman. Chuẩn bị sẵn request, trường file và response thật. Chưa có mã/runtime trong checkout nên không dựng ảnh UI hoặc JSON giả. Endpoint cần chốt theo route thật: PDF và README đang ghi khác nhau.", "Theo yêu cầu báo cáo trong ảnh · runtime/API chưa được xác minh từ checkout")
    card(s, "1. Trên ứng dụng", "Tải ảnh thật có một hoặc nhiều biển.\nChạy nhận diện và chỉ ra bbox, tên lớp, số biển.\nNêu một trường hợp bỏ sót nếu có.", 120, 270, 800, 430)
    card(s, "2. Trên Postman", "Gửi cùng ảnh tới endpoint nhận diện.\nChỉ ra method, trường file, mã HTTP và JSON thật.\nChuẩn bị request để chỉ cần nhấn Send.", 960, 270, 840, 430)
    banner(s, "CẦN BỔ SUNG DEMO THẬT · Trang này là kịch bản trình diễn, chưa phải kết quả kiểm thử ứng dụng.", 780, 150, size=29)

    s = slide("Workflow từ ảnh đầu vào đến kết quả", "THIẾT KẾ GIẢI PHÁP", 60,
              "Luồng dịch vụ là thiết kế dự kiến vì chưa có mã frontend/backend trong checkout. Training diễn ra offline; request chỉ gọi model suy luận. Chưa xác nhận checkpoint deployed trùng best.pt trong log.", "Nguồn: thiết kế trong báo cáo; bộ slide cũ trang 2–3 cho đầu vào/đầu ra")
    for i, (title, body) in enumerate([("ẢNH ĐẦU VÀO", "0, 1 hoặc nhiều biển"), ("API / CHUẨN BỊ ẢNH", "Kiểm tra file và kích thước"), ("YOLO26 SMALL", "Suy luận từ checkpoint"), ("KẾT QUẢ", "Lớp · bbox · điểm dự đoán")]):
        x = 120 + i * 430
        card(s, title, body, x, 355, 390, 285, LAVENDER if i == 2 else LIGHT, size=28)
        if i < 3:
            text(s, "→", x + 396, 454, 45, 70, 46, PURPLE, "bold")
    banner(s, "Phân loại crop: đã biết vị trí biển.  Detection: phải tìm cả vị trí và loại biển trên ảnh đầy đủ.", 755, 170, size=30)

    s = slide("VR-TSD: nguồn gốc và các version dữ liệu", "DỮ LIỆU", 75,
              "Nguồn là dự án/công trình VR-TSD, Roboflow là nền tảng quản lý/export. Các version khác cả số lớp và split, không chỉ resize. v7 tổng/test và recipe dựa hồ sơ Roboflow trước; train/val được log xác nhận. EDA v1: 6 lỗi nhãn, 130 ảnh gắn cờ mờ, 81 ảnh gắn cờ tối. Số cờ không đồng nghĩa ảnh phải loại.", "Nguồn: dự án VR-TSD · Preprocessing/Resnet/Yolo_v26s.ipynb và hồ sơ Roboflow")
    text(s, "VR-TSD · ảnh/video giao thông Việt Nam · camera hành trình và điện thoại", 120, 245, 1680, 75, 29)
    table(s, [["Version", "Vai trò / xử lý", "Quy mô được ghi nhận"], ["v1", "Khảo sát dữ liệu ban đầu", "8.078 ảnh · 58 lớp"], ["v2", "512×512 · ResNet / Faster R-CNN", "5.247 train · 1.615 val · 56 lớp"], ["v4", "Thử nghiệm mang tên YOLOv8", "Chưa có thống kê đầy đủ"], ["v7", "640×640 · tương phản + augmentation", "13.125 ảnh · 49 lớp"]], 120, 350, [200, 740, 740], 90, 27, highlight=4)
    banner(s, "Version dữ liệu thay đổi cả lớp và split → các kết quả chưa tạo thành phép so sánh công bằng.", 855, 110, size=28)

    s = slide("Hai tiêu chí chính cho detection", "THIẾT KẾ ĐÁNH GIÁ", 45,
              "IoU là giao chia hợp hai bbox. mAP lấy trung bình AP các lớp. P/R là số hỗ trợ phân tích bỏ sót/nhầm, không cộng vào một điểm tổng hợp. ResNet crop dùng accuracy và Macro-F1, không xếp hạng chung với detection. Train để học, val để chọn checkpoint, test để đo cuối. Small hiện chưa có mAP train và test.", "Nguồn: Ultralytics Performance Metrics; helper đánh giá trong Resnet.ipynb")
    card(s, "mAP50", "AP trung bình các lớp\ntại IoU = 0,50.\nĐánh giá phát hiện ở một ngưỡng định vị.", 120, 290, 800, 400, LAVENDER, 32)
    card(s, "mAP50–95", "Trung bình qua các ngưỡng\nIoU 0,50 → 0,95, bước 0,05.\nKhắt khe hơn về vị trí bbox.", 960, 290, 840, 400, LIGHT, 32)
    banner(s, "TRAIN để học → VALIDATION để chọn → TEST để đánh giá cuối.\nPrecision / Recall và AP theo lớp dùng để phân tích lỗi.", 775, 175, size=30)

    s = slide("ResNet: phân loại với học phần dư", "LÝ THUYẾT · CNN CÓ GIÁM SÁT", 60,
              "Residual block học F(x) rồi cộng nhánh tắt phù hợp kích thước: y=F(x)+x. ResNet-18/34 dùng basic block, 50/101/152 dùng bottleneck. Nhóm dùng ResNet-50 pretrained ImageNet, cross-entropy, AdamW; 10 epoch, batch16. Chỉ nêu cấu hình ngắn; không kể tiến trình từng lần thử. Accuracy crop không đại diện khả năng tìm biển trong ảnh đầy đủ.", "Nguồn: He et al. (ResNet); TorchVision; Resnet.ipynb cell 13,17,21")
    card(s, "Ý tưởng và họ thuật toán", "CNN phân loại ảnh + residual connection.\ny = F(x) + x\nCrop theo nhãn → ResNet-50 → một lớp biển.", 120, 280, 780, 370, LIGHT, 30)
    table(s, [["Biến thể", "Kiểu khối", "Nhóm sử dụng"], ["18 / 34", "Basic block", "Chưa có run"], ["50", "Bottleneck", "Đã train"], ["101 / 152", "Bottleneck", "Giới thiệu"]], 960, 280, [250, 280, 310], 88, 26, highlight=2)
    card(s, "Ưu điểm", "Tận dụng pretrained.\nKhảo sát riêng đặc trưng biển báo.", 120, 715, 800, 225, LAVENDER, 28)
    card(s, "Nhược điểm", "Cần crop có sẵn vị trí.\nKhông tự trả danh sách bbox.", 960, 715, 840, 225, LIGHT, 28)

    s = slide("Faster R-CNN: phát hiện hai giai đoạn", "LÝ THUYẾT · TWO-STAGE DETECTOR", 60,
              "Backbone trích đặc trưng; FPN kết hợp nhiều mức; RPN đề xuất vùng; nhánh RoI phân loại và tinh chỉnh bbox. Detector được pretrained COCO, thay predictor, train AdamW 10epoch batch2. Ưu là ảnh đầy đủ và đặc trưng nhiều mức. Nhược là thêm xử lý vùng, chưa có đo tốc độ cùng điều kiện để so với YOLO. Tên model v2 không phải dataset v2.", "Nguồn: Faster R-CNN (Ren et al.); FPN (Lin et al.); TorchVision; Resnet.ipynb")
    banner(s, "Ảnh → ResNet + FPN → RPN đề xuất vùng → RoI → lớp + bbox", 255, 100, size=31)
    card(s, "Vai trò và đánh đổi", "Ưu: nhiều đối tượng trên ảnh đầy đủ; đặc trưng nhiều mức.\nHạn chế: có thêm bước đề xuất và xử lý RoI.\nChưa đo tốc độ chung để định lượng chênh lệch.", 120, 410, 750, 485, LIGHT, 29)
    table(s, [["Cấu hình TorchVision", "Trạng thái"], ["ResNet-50-FPN", "Đã train"], ["ResNet-50-FPN v2", "Chưa thử"], ["MobileNetV3-FPN", "Chưa thử"], ["MobileNetV3-320-FPN", "Chưa thử"]], 930, 410, [580, 290], 91, 25, highlight=1)

    s = slide("YOLO: họ mô hình và các biến thể", "LÝ THUYẾT · ONE-STAGE DETECTOR", 75,
              "YOLO dự đoán từ backbone/neck/head, không có bước đề xuất vùng riêng như Faster R-CNN. YOLOv8 có anchor-free split head. YOLO26 DFL-free, hỗ trợ nhánh NMS-free, dùng các cập nhật training MuSGD/Progressive Loss/STAL. Đây là lý thuyết của framework, chưa được nhóm ablate riêng. YOLOv8 có mâu thuẫn tên run/Model Type, kích cỡ chưa xác minh. Small và Medium là kích cỡ của YOLO26; không gọi là các epoch hoặc version dataset.", "Nguồn: Ultralytics YOLOv8/YOLO26; Yolo_v26s.ipynb cell 17–19")
    card(s, "Cách hoạt động", "Ảnh → backbone → neck → head → lớp + bbox.\nƯu: xử lý ảnh đầy đủ trong một pipeline.\nHạn chế cần kiểm tra: biển nhỏ, lớp tương tự, mất cân bằng.", 120, 285, 790, 445, LIGHT, 29)
    table(s, [["Thế hệ / kích cỡ", "Trong đề tài"], ["YOLOv8 n/s/m/l/x", "Có run, size chưa rõ"], ["YOLO26 n", "Chưa thử"], ["YOLO26 s (Small)", "Đã train · CHỌN"], ["YOLO26 m (Medium)", "Có kết quả khảo sát"], ["YOLO26 l / x", "Chưa thử"]], 960, 285, [440, 400], 74, 25, highlight=3)
    banner(s, "Small / Medium = kích cỡ mô hình · v7 = version dữ liệu · Best = checkpoint.\nYOLO26: DFL-free, hỗ trợ end-to-end; optimizer thực tế của run Small là MuSGD.", 795, 160, size=27)

    s = slide("Tổng hợp khảo sát và lựa chọn mô hình", "CHỐT MÔ HÌNH TRƯỚC KHI ĐI SÂU HUẤN LUYỆN", 45,
              "Đây là bảng khảo sát theo từng nguồn, chưa xếp hạng kiến trúc công bằng. Không so Medium test91.8 với Small val89.2. ResNet crop accuracy86.93 macroF1 79.36 trình bày riêng. Chọn Small vì đúng tác vụ, có val và đầy đủ log/49lớp. Kiểm thử vài ảnh ngoài dataset chỉ định tính, chưa đủ chứng minh không overfit.", "Nguồn: Resnet.ipynb cell 21; Yolo_v26s.ipynb cell 19; hồ sơ Roboflow")
    table(s, [["Detector", "Data", "Split", "mAP50", "mAP50–95"], ["Faster R-CNN", "v2", "Val", "71,46%", "48,58%"], ["YOLOv8*", "v4", "Test", "39,1%", "—"], ["YOLO26 Medium", "v7", "Val", "89,0%", "—"], ["YOLO26 Small", "v7", "Val", "89,2%", "72,1%"]], 120, 320, [350, 100, 170, 210, 250], 88, 25, highlight=4)
    card(s, "CHỌN SMALL", "Đúng tác vụ detection.\nCó kết quả validation.\nCó log đủ để phân tích.\nVRSTDv26s_Best", 1250, 320, 550, 440, LAVENDER, 29)
    banner(s, "Khác dataset / split / evaluator → chưa so sánh công bằng.\n* Danh tính run YOLOv8 chưa thống nhất. Dấu —: chưa có số liệu.", 815, 140, size=27)

    s = slide("Baseline → xử lý → mô hình cuối", "SO SÁNH TRƯỚC–SAU", 90,
              "Phân biệt kế hoạch đối chứng và kết quả đã có. B0/B1/B2 chưa có output nên không tính delta. F là cấu hình Small/v7 có log, chưa chứng minh chuỗi nối tiếp B0→B1→B2→F. Giữ tập lớp và manifest đánh giá cố định trước khi train so sánh. Không lấy ResNet crop làm baseline detection, không lấy epoch1 hoặc last/best làm hai cấu hình cải tiến.", "Nguồn: rà soát ba notebook; bảng thiết kế đối chứng trong báo cáo chương 4")
    text(s, "Cần cùng YOLO26 Small, tập lớp, ảnh đánh giá và evaluator để kết luận hiệu quả xử lý.", 120, 255, 1680, 85, 29)
    table(s, [["Mốc", "Thay đổi cần đối chiếu", "Trạng thái", "mAP50", "mAP50–95"], ["B0", "Chỉ xử lý bắt buộc", "Chưa có run", "Chưa có", "Chưa có"], ["B1", "Bổ sung xử lý dữ liệu", "Chưa có run", "Chưa có", "Chưa có"], ["B2", "Thay nhóm augmentation", "Chưa có run", "Chưa có", "Chưa có"], ["F", "Small / v7 / 100 epoch", "Có log + val", "89,2%", "72,1%"]], 120, 385, [140, 600, 360, 290, 290], 88, 26, highlight=4)
    banner(s, "Chưa có đối chứng để tính mức tăng do xử lý. Các mốc epoch ở slide sau là một lần train.", 865, 100, size=27)

    s = slide("Quá trình huấn luyện YOLO26 Small", "CHỈ ĐI SÂU MÔ HÌNH ĐƯỢC CHỌN", 75,
              "Code batch=-1, optimizer auto; log thực tế batch25 và MuSGD lr0.01 momentum0.9. 100epoch640T4. Hiển thị validation curve và train cls loss đúng100hàng log. Không có chuỗi YOLO val loss để ghép train–val loss. Trình bày giai đoạn tăng nhanh rồi chậm, không kết luận tác dụng từng augmentation hoặc không overfitting. Full3loss ở phụ lục.", "Nguồn: Yolo_v26s.ipynb cell 19; 100 hàng log, không train lại")
    banner(s, "v7 · 640×640 · 100 epoch · batch thực tế 25 · MuSGD · Tesla T4", 245, 100, size=29)
    image(s, ASSET / "small_validation.png", 120, 390, 820, 450)
    image(s, ASSET / "small_train_loss.png", 980, 390, 820, 450)
    banner(s, "Train loss giảm; validation cải thiện nhanh ban đầu rồi chậm lại.\nĐây là diễn biến một run, chưa phải thí nghiệm tách tác dụng từng xử lý.", 860, 115, size=26)

    s = slide("Kết quả cuối và các lớp còn bị bỏ sót", "VALIDATION BEST.PT · KHÔNG PHẢI TEST", 75,
              "Validation best:1598ảnh2981instances49lớp;P94.5R85.9 mAP50 89.2mAP95 72.1. 423a recall10.2AP30.4;420 recall30.8AP34.2;421 recall31.7AP35.7. Chưa có ảnh dự đoán để kết luận lỗi do nhỏ/mờ/nhầm lớp. Một số lớp chỉ2–3samples nên AP100 không chứng minh tổng quát. Chưa có mAPtrain và testSmall. Không dùng testMedium thay Small.", "Nguồn: Yolo_v26s.ipynb cell 19, block validating train-4/weights/best.pt")
    for x, value, label in [(120, "89,2%", "mAP50"), (650, "72,1%", "mAP50–95")]:
        rect(s, x, 260, 490, 185, PURPLE)
        text(s, value, x + 34, 280, 420, 90, 72, "#ffffff", "title")
        text(s, label, x + 34, 382, 420, 45, 29, "#ffffff", "bold")
    text(s, "1.598 ảnh\n2.981 đối tượng\n49 lớp", 1230, 285, 550, 150, 33, NAVY, "bold")
    image(s, ASSET / "small_weak_classes.png", 120, 510, 1010, 360)
    card(s, "Giới hạn đánh giá", "Train: có loss, chưa có mAP.\nVal: có chỉ số best.pt.\nTest Small: chưa có output.\nẢnh ngoài data: mới định tính.", 1180, 520, 620, 350, LIGHT, 27)
    text(s, "Các lớp 423a / 420 / 421 có Recall lần lượt 10,2% / 30,8% / 31,7%.", 120, 910, 1680, 60, 27)

    s = slide("Khó khăn, kết luận và việc cần hoàn thiện", "TỔNG KẾT", 60,
              "Nêu trải nghiệm thật: bbox diện tích0, YAML path, metadata khác code, auto config khác log, quản lý run/version. Kết luận dựa val của Small. Bổ sung baseline, train/test, ảnh lỗi và demo thật. Không khẳng định giảm tai nạn hoặc thời gian thực. Các slide14–21 chỉ phục vụ hỏi đáp.", "Nguồn: notebook và báo cáo; chi tiết thử nghiệm giữ ở phụ lục")
    card(s, "Kết quả đã có", "Chọn VRSTDv26s_Best.\nmAP50 89,2%\nmAP50–95 72,1%\nTrên validation v7.", 120, 295, 530, 490, LAVENDER, 31)
    card(s, "Khó khăn thực hiện", "Bbox lỗi / diện tích 0.\nĐường dẫn split YAML.\nTên mô hình khác tiêu đề.\nLưu và truy nguồn từng run.", 695, 295, 530, 490, LIGHT, 30)
    card(s, "Cần hoàn thiện", "Baseline có đối chứng.\nMetric train / test Small.\nẢnh phân tích lỗi thật.\nDemo ứng dụng + Postman.", 1270, 295, 530, 490, LIGHT, 30)
    banner(s, "Từ khảo sát nhiều mô hình → chọn một mô hình → trình bày kết quả có bằng chứng.", 850, 110, size=29)

    # Appendices, kept outside the timed main talk.
    s = slide("Phụ lục · Khảo sát dữ liệu v1", "HỎI ĐÁP · DỮ LIỆU", notes="130/81 là cờ theo ngưỡng, không phải kết luận ảnh hỏng. Sáu lỗi nhãn không đồng nghĩa sáu lớp lỗi. Hash trùng pixel không loại trừ frame gần nhau. Chỉ biểu đồ lớp trang1 xuất hiện ở đây; toàn bộ4trang trong tài nguyên.", source="Nguồn: Preprocessing.ipynb cell 13,15,19,31,33")
    text(s, "8.078 ảnh · 58 lớp · 13.045 bbox hợp lệ · 6 lỗi nhãn", 120, 245, 1680, 60, 34, PURPLE, "bold")
    image(s, DATA / "eda_class_distribution.png", 120, 345, 790, 520)
    image(s, DATA / "eda_image_quality.png", 960, 345, 840, 330)
    card(s, "Cờ chất lượng", "130 ảnh có khả năng mờ.\n81 ảnh có khả năng thiếu sáng.\nCần kiểm tra thủ công.", 960, 710, 840, 240, LIGHT, 29)

    s = slide("Phụ lục · Chuẩn bị dữ liệu theo từng nhánh", "HỎI ĐÁP · PREPROCESSING", notes="Giữ tách export augmentation và augmentation trực tuyến. Chưa có ảnh trước–sau cùng một nguồn để chứng minh hiệu quả riêng. Lật ngang cần xem lại các lớp trái/phải. Versionv1v2v7 thay đổi lớp/split, chưa có manifest nốiđủ.", source="Nguồn: Resnet.ipynb helper; Yolo_v26s.ipynb và hồ sơ export v7")
    table(s, [["Nhánh", "Dữ liệu và xử lý", "Đầu vào mô hình"], ["ResNet-50", "v2 · crop theo bbox nhãn\nPad + resize · chuẩn hóa ImageNet", "Crop 224×224"], ["Faster R-CNN", "v2 · chuyển nhãn YOLO sang bbox\nGiữ nhiều đối tượng trong ảnh", "Ảnh 512×512"], ["YOLO26 Small", "v7 · tương phản + augmentation export\nAugmentation trực tuyến khi train", "Ảnh 640×640"]], 120, 310, [350, 900, 430], [85, 140, 140, 140], 28)
    banner(s, "Export tạo tập ảnh đầu vào; augmentation trực tuyến biến đổi ảnh trong vòng train.", 860, 110, size=29)

    s = slide("Phụ lục · Kết quả các thử nghiệm khảo sát", "HỎI ĐÁP · GIỮ ĐÚNG DATASET VÀ SPLIT", notes="FasterR-CNN P/R từ helper threshold0.5IoU0.5. Roboflow threshold/matching chưa có đủmetadata. ResNetbestepoch3, Fasterbest9. YOLOv8identitymâu thuẫngiữfootnote. Khác evaluator/split chưa thể xếphạngchung.", source="Nguồn: Resnet.ipynb cell21; hồ sơ Roboflow/PDF; Small best validation")
    table(s, [["Mô hình", "Data/split", "mAP50", "Precision", "Recall"], ["Faster R-CNN", "v2 / Val", "71,46%", "73,50%", "68,32%"], ["YOLOv8*", "v4 / Test", "39,1%", "29,8%", "41,7%"], ["YOLO26 Medium", "v7 / Val", "89,0%", "—", "—"], ["YOLO26 Medium", "v7 / Test", "91,8%", "96,7%", "88,0%"], ["YOLO26 Small", "v7 / Val", "89,2%", "94,5%", "85,9%"]], 120, 300, [430, 350, 300, 300, 300], 86, 26, highlight=5)
    banner(s, "ResNet crop / v2 Val: accuracy 86,93%, Macro-F1 79,36%.\n* Tên run YOLOv8 cần xác minh; dấu — là chưa có số liệu.", 850, 125, size=27)

    s = slide("Phụ lục · YOLO26 và thuật toán huấn luyện", "HỎI ĐÁP · Ý TƯỞNG THUẬT TOÁN", notes="Giải thích ngắn DFLfree, optionalNMSfree, MuSGD hybridMuonSGD, ProgressiveLoss vàSTAL. Đây là mô tả kiến trúcframeworktheoofficialdocs, không phải kỹ thuật do nhóm tự cài hoặcablate. RunSmall cóbox/cls/l1loss,khôngđổil1thànhdfl. KhônggiảđịnhmọichếđộYOLO26đềuNMSfree.", source="Nguồn: docs.ultralytics.com/models/yolo26; log Ultralytics 8.4.245")
    table(s, [["Thành phần", "Ý tưởng", "Bằng chứng của nhóm"], ["DFL-free", "Đầu hồi quy bỏ Distribution Focal Loss", "Log dùng box / cls / l1 loss"], ["End-to-end", "Hỗ trợ nhánh suy luận không cần NMS", "Chưa benchmark riêng các chế độ"], ["MuSGD", "Kết hợp cập nhật Muon và SGD", "Optimizer thực tế trong log"], ["Progressive Loss / STAL", "Điều chỉnh giám sát / gán mẫu dương nhỏ", "Kiến thức framework; chưa ablate"]], 120, 300, [360, 810, 510], [90, 110, 110, 110, 145], 27)

    s = slide("Phụ lục · Cấu hình thực tế của run Small", "HỎI ĐÁP · CODE VÀ LOG", notes="Giátrịcodeautokhácgiátrịthựctếbatch25workers4. Trainsaveperiod10patience0cacheRAM. Gaussian/blurcomment2.8khôngthaykernel3x3actual. Thờigian4.786giờ theo T4khôngsuyratốcđộAPI. Fullhistory100CSVcótronggói.", source="Nguồn: Yolo_v26s.ipynb cell18–19")
    table(s, [["Tham số", "Code", "Log / cách đọc"], ["Epoch / input", "100 / 640", "100 epoch · 640×640"], ["Batch / workers", "-1 / 16", "Batch 25 / workers 4"], ["Optimizer", "auto", "MuSGD · lr 0,01 · momentum 0,9"], ["Flip / mosaic", "0,17 ngang / 0,20", "Tắt flip dọc; close_mosaic=0"], ["Blur / grayscale", "Kernel 3×3 / ToGray", "Mỗi phép xác suất 0,20"], ["AMP / GPU / thời gian", "Bật / CUDA:0", "Tesla T4 · 4,786 giờ"]], 120, 285, [430, 560, 690], 87, 26)

    s = slide("Phụ lục · Nguồn số liệu và phần cần bổ sung", "HỎI ĐÁP · TRUY NGUỒN", notes="Lý thuyếtResNet/Faster/FPN lấypaper gốc; YOLOtheoofficialdocs. MetricSmallN3cell19. Chưaweightlocal/hashdeployed; cell60epochvàONNXkhôngoutput. Một MSSVLêHồngSơn trongCanva khácPDF, chưa tựđổi. Ảnh đồthị cũ ở2trangsau làảnhxemtrướctừCanva, khôngdùngđọcgiátrịchínhxác. NguyênảnhCanvavẫntrongdeckgốc13/16.", source="Nguồn: notebook, hồ sơ slide và lần đọc trực tiếp Canva ngày 21/12/2026")
    card(s, "Đã có bằng chứng", "Small: 100 epoch và 49 lớp.\nResNet / Faster: mỗi nhánh 10 epoch.\nEDA v1 và biểu đồ chất lượng.\nCanva: đã đọc chữ và ảnh 21 trang.", 120, 290, 800, 500, LAVENDER, 29)
    card(s, "Cần bổ sung / xác minh", "Baseline Small có đối chứng.\nMetric train và test Small.\nẢnh dự đoán và demo API thật.\nDanh tính run YOLOv8.\nMSSV Lê Hồng Sơn khác giữa slide/PDF.", 960, 290, 840, 500, LIGHT, 28)
    banner(s, "Notebook output → CSV/biểu đồ → slide. Không lấy ước lượng từ ảnh đồ thị làm số cuối chính xác.", 850, 120, size=27)

    for original, title in [(13, "Phụ lục · Đồ thị thử nghiệm mang tên YOLOv8"), (16, "Phụ lục · Đồ thị YOLO26 Medium")]:
        s = slide(title, "ẢNH GỐC ĐÃ CÓ TRONG BỘ CANVA", notes=f"Bằng chứng là trang {original} trong bộ Canva gốc DAHeMA_r4DM. Ảnh ở đây là bản xem trước được phép đọc, không thay thế asset gốc độ phân giải cao. Tài khoản connector không được truy xuất asset rời. Muốn chuyển nguyên trang gốc sang bộ mới cần thao tác merge được người dùng duyệt. Không đọc số cuối chính xác từ đồ thị này.", source=f"Nguồn: Canva DAHeMA_r4DM, trang {original} · bản xem trước; giữ đồ thị ở phụ lục")
        image(s, ASSET / f"before_{original:02d}.png", 160, 245, 1600, 650)
        text(s, "Ảnh xem trước của slide đã có · số liệu cuối vẫn lấy từ bảng/log có nguồn.", 120, 920, 1680, 60, 26, MUTED)


def rgb(hex_color):
    return tuple(int(hex_color[i:i + 2], 16) / 255 for i in (1, 3, 5))


def render():
    prs = Presentation()
    prs.slide_width, prs.slide_height = Inches(40 / 3), Inches(7.5)
    pdf = pymupdf.open()
    html_pages = []
    picture_dir = OUT / "assets"
    picture_dir.mkdir(exist_ok=True)
    for index, s in enumerate(slides, 1):
        p = prs.slides.add_slide(prs.slide_layouts[6])
        bg = s.get("background", "#ffffff")
        p.background.fill.solid()
        p.background.fill.fore_color.rgb = RGBColor.from_string(bg[1:])
        page = pdf.new_page(width=960, height=540)
        page.draw_rect(page.rect, color=rgb(bg), fill=rgb(bg))
        for key, path in font_paths.items():
            page.insert_font(fontname=key, fontfile=str(path))
        objects_html = []
        for obj in s["objects"]:
            x, y, w, h = [obj[k] for k in ["x", "y", "w", "h"]]
            bounds = pymupdf.Rect(x / 2, y / 2, (x + w) / 2, (y + h) / 2)
            assert x >= 0 and y >= 0 and x + w <= 1921 and y + h <= 1081
            position = f"position:absolute;left:{x:.2f}px;top:{y:.2f}px;width:{w:.2f}px;height:{h:.2f}px;"
            if obj["kind"] == "rect":
                shape = p.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE if obj["radius"] else MSO_SHAPE.RECTANGLE,
                    Inches(x / 144), Inches(y / 144), Inches(w / 144), Inches(h / 144))
                if obj["radius"]:
                    shape.adjustments[0] = .06
                shape.fill.solid()
                shape.fill.fore_color.rgb = RGBColor.from_string(obj["fill"][1:])
                shape.line.fill.background()
                page.draw_rect(bounds, color=rgb(obj["fill"]), fill=rgb(obj["fill"]))
                objects_html.append(f"<div style='{position}background:{obj['fill']};border-radius:{18 if obj['radius'] else 0}px'></div>")
            elif obj["kind"] == "image":
                path = Path(obj["path"])
                p.shapes.add_picture(str(path), Inches(x / 144), Inches(y / 144), Inches(w / 144), Inches(h / 144))
                page.insert_image(bounds, filename=str(path))
                filename = path.name
                if not (picture_dir / filename).exists():
                    shutil.copyfile(path, picture_dir / filename)
                objects_html.append(f"<img src='assets/{filename}' style='{position}'/>")
            else:
                box = p.shapes.add_textbox(Inches(x / 144), Inches(y / 144), Inches(w / 144), Inches(h / 144))
                tf = box.text_frame
                tf.margin_top = tf.margin_bottom = tf.margin_left = tf.margin_right = 0
                tf.word_wrap = False
                for j, line in enumerate(obj["text"].split("\n")):
                    para = tf.paragraphs[0] if j == 0 else tf.add_paragraph()
                    para.text = line
                    para.font.name = "Anton" if obj["style"] == "title" else "Montserrat"
                    para.font.size = Pt(obj["size"] / 2)
                    para.font.bold = obj["style"] == "bold"
                    para.font.color.rgb = RGBColor.from_string(obj["color"][1:])
                    para.space_after = para.space_before = Pt(0)
                    para.line_spacing = Pt(obj["size"] / 2 * 1.23)
                    baseline = y / 2 + obj["size"] / 2 * .98 + j * obj["size"] / 2 * 1.23
                    page.insert_text((x / 2, baseline), line, fontname=obj["style"], fontsize=obj["size"] / 2, color=rgb(obj["color"]))
                family = "Anton" if obj["style"] == "title" else "Montserrat"
                weight = 700 if obj["style"] == "bold" else 400
                objects_html.append(f"<div style='{position}font-family:{family},sans-serif;font-size:{obj['size']}px;font-weight:{weight};line-height:1.23;color:{obj['color']};white-space:pre-wrap'>{html.escape(obj['text'])}</div>")
        p.notes_slide.notes_text_frame.text = s["notes"] + "\n\nNguồn: " + s["source"]
        notes = html.escape(s["notes"], quote=True)
        html_pages.append(f"<section data-document-role='page' data-label='{html.escape(s['title'], quote=True)}' data-speaker-notes='{notes}' style='position:relative;width:1920px;height:1080px;overflow:hidden;background:{bg};margin-bottom:30px'>" + "".join(objects_html) + "</section>")
    prs.save(OUT / "NHOM_11_SLIDE_CHINH_SUA.pptx")
    pdf.set_metadata({"title": "Nhóm 11 · Slide biên tập theo plan", "author": "Nhóm 11"})
    pdf.set_toc([[1 if i < 13 else 2, s["title"], i + 1] for i, s in enumerate(slides)])
    pdf.save(OUT / "NHOM_11_SLIDE_CHINH_SUA.pdf", garbage=4, deflate=True)
    preview_dir = OUT / "previews"
    preview_dir.mkdir(exist_ok=True)
    thumbs = []
    for i, page in enumerate(pdf):
        page.get_pixmap(matrix=pymupdf.Matrix(1.0, 1.0)).save(preview_dir / f"slide_{i+1:02d}.png")
        pix = page.get_pixmap(matrix=pymupdf.Matrix(.5, .5), alpha=False)
        thumbs.append(Image.frombytes("RGB", (pix.width, pix.height), pix.samples))
    tw, th = thumbs[0].size
    sheet = Image.new("RGB", (tw * 3, (th + 24) * 7), "#e8ecf3")
    d = ImageDraw.Draw(sheet)
    for i, thumb in enumerate(thumbs):
        x, y = i % 3 * tw, i // 3 * (th + 24)
        sheet.paste(thumb, (x, y))
        d.text((x + 8, y + th + 5), str(i + 1), fill=NAVY)
    sheet.save(preview_dir / "contact_sheet.png")
    pdf.close()
    font_dir = OUT / "fonts"
    font_dir.mkdir(exist_ok=True)
    for path in FONTS.glob("*"):
        if path.name != "Montserrat-variable.ttf":
            shutil.copyfile(path, font_dir / path.name)
    css = "@font-face{font-family:Anton;src:url(fonts/Anton-Regular.ttf)}@font-face{font-family:Montserrat;src:url(fonts/Montserrat-Regular.ttf)}@font-face{font-family:Montserrat;src:url(fonts/Montserrat-Bold.ttf);font-weight:700}body{margin:0;background:#e8ecf3}"
    (OUT / "slides.html").write_text("<!doctype html><html lang='vi'><head><meta charset='utf-8'><title>Nhóm 11 · Slide chỉnh sửa</title><style>" + css + "</style></head><body>" + "".join(html_pages) + "</body></html>", encoding="utf-8")
    with zipfile.ZipFile(OUT / "CANVA_IMPORT.zip", "w", zipfile.ZIP_DEFLATED) as z:
        z.write(OUT / "slides.html", "index.html")
        for folder in [picture_dir, font_dir]:
            for path in folder.iterdir():
                if path.is_file():
                    z.write(path, path.relative_to(OUT))


def write_copy_and_verify():
    assert len(slides) == 21 and sum(s["seconds"] for s in slides[:13]) == 900
    lines = ["# Nội dung slide biên tập lại — Nhóm 11", "", "Ngày 21/12/2026. Đã đọc lại chữ và ảnh của 21 trang Canva hiện tại trước khi biên tập. Bản này có 13 slide chính / 15 phút và 8 slide phụ lục. Báo cáo đang chỉnh được giữ nguyên.", "", "Nguồn slide hiện tại: Canva `DAHeMA_r4DM`. Các ảnh đồ thị đã có ở trang 13 và 16 được giữ dưới dạng ảnh xem trước ở phụ lục; bản gốc trên Canva có độ phân giải cao hơn. Không dùng ảnh đồ thị để suy ra giá trị cuối chính xác.", ""]
    for i, s in enumerate(slides, 1):
        lines += [f"## Slide {i:02d} — {s['title']}", "", f"**Vai trò:** {'Nội dung chính' if i <= 13 else 'Phụ lục hỏi đáp'}" + (f" · {s['seconds']} giây" if i <= 13 else ""), "", "### Nội dung trên slide", ""]
        for obj in s["objects"]:
            if obj["kind"] == "text" and obj["y"] >= 230 and obj["y"] < 1000:
                lines.append(obj["text"].replace("\n", "  \n"))
                lines.append("")
            elif obj["kind"] == "image":
                path = Path(obj["path"])
                rel = path.relative_to(ROOT / "docs")
                lines += [f"![Hình minh họa có nguồn](<{rel.as_posix()}>)", ""]
        lines += ["### Ghi chú thuyết trình", "", s["notes"], "", "**Nguồn:** " + s["source"], ""]
    copy_path = ROOT / "docs/SLIDE_CONTENT_REVISED.md"
    copy_path.write_text("\n".join(lines), encoding="utf-8")
    portable_copy = "\n".join(lines).replace("slide_assets/revision_2026-12-21/", "assets/").replace("report_assets/", "assets/")
    (OUT / copy_path.name).write_text(portable_copy, encoding="utf-8")
    scene_path = ASSET / "revised_scene.json"
    scene_path.write_text(json.dumps(slides, ensure_ascii=False, indent=2), encoding="utf-8")
    deck = Presentation(OUT / "NHOM_11_SLIDE_CHINH_SUA.pptx")
    pdf = pymupdf.open(OUT / "NHOM_11_SLIDE_CHINH_SUA.pdf")
    assert len(deck.slides) == len(pdf) == 21
    assert len([s for s in deck.slides if s.notes_slide.notes_text_frame.text.strip()]) == 21
    text_pdf = "\n".join(p.get_text() for p in pdf)
    for value in ["89,2%", "72,1%", "ResNet", "Faster R-CNN", "Baseline", "Chưa có run"]:
        assert value in text_pdf, value
    review = {"date": "2026-12-21", "reviewed_original_canva_pages": 21, "main_slides": 13, "appendix_slides": 8,
              "talk_seconds": 900, "pptx_pages": len(deck.slides), "pdf_pages": len(pdf), "presenter_notes_pages": 21,
              "report_documents_modified": False, "original_canva_saved_edits": False,
              "original_chart_pages": [13, 16], "original_chart_previews_only": True,
              "baseline_and_small_test_available": False, "visual_review": "pending"}
    pdf.close()
    (OUT / "review.json").write_text(json.dumps(review, ensure_ascii=False, indent=2), encoding="utf-8")
    print(json.dumps(review, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    charts()
    content()
    render()
    write_copy_and_verify()
