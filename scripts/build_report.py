"""Build report figures and portable DOCX/HTML/PDF from the Markdown source.

Run collect_report_evidence.py first. No network or model execution is used.
"""
from __future__ import annotations

import base64
import hashlib
import json
import re
import shutil
import zipfile
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch
import markdown
import pandas as pd
import pymupdf
from bs4 import BeautifulSoup, NavigableString, Tag
from docx import Document
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Cm, Pt, RGBColor
from PIL import Image

ROOT = Path(__file__).resolve().parents[1]
DOCS = ROOT / "docs"
ASSETS = DOCS / "report_assets"
OUTPUT = ROOT / "reports" / "bao_cao_nhom_11"
OUTPUT.mkdir(parents=True, exist_ok=True)
SOURCE = DOCS / "BAO_CAO_CUOI_KY_NHOM_11.md"
NAME = "BAO_CAO_CUOI_KY_NHOM_11"
NAVY, PURPLE, GRAY = "#18324f", "#7255a2", "#5c6775"
plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 10, "axes.spines.top": False,
                     "axes.spines.right": False, "axes.titleweight": "bold", "axes.labelcolor": NAVY,
                     "text.color": NAVY, "savefig.facecolor": "white"})


def save_figure(fig, filename):
    fig.savefig(ASSETS / filename, dpi=180, bbox_inches="tight", facecolor="white")
    plt.close(fig)


def diagram(filename, rows, title, footnote):
    fig, ax = plt.subplots(figsize=(11.6, 1.45 * len(rows) + 1.0))
    ax.set_xlim(0, 1)
    ax.set_ylim(0, 1)
    ax.axis("off")
    nrows = len(rows)
    for row_idx, row in enumerate(rows):
        y = 0.79 - row_idx * (0.66 / max(nrows, 1))
        count = len(row)
        width = 0.89 / count
        height = min(0.23, 0.48 / nrows)
        for i, value in enumerate(row):
            x = 0.035 + i * (0.96 / count)
            patch = FancyBboxPatch((x, y - height / 2), width, height,
                boxstyle="round,pad=0.008,rounding_size=0.014", facecolor="#f0edf7", edgecolor=PURPLE, linewidth=1.2)
            ax.add_patch(patch)
            ax.text(x + width / 2, y, value, ha="center", va="center", fontsize=10)
            if i:
                prev_right = 0.035 + (i - 1) * (0.96 / count) + width
                ax.annotate("", xy=(x - 0.005, y), xytext=(prev_right + 0.003, y),
                            arrowprops={"arrowstyle": "->", "color": NAVY, "lw": 1.25})
    ax.set_title(title, loc="left", fontsize=13, pad=12)
    ax.text(0.035, 0.04, footnote, fontsize=9, color=GRAY, va="bottom")
    save_figure(fig, filename)


def figures():
    history = pd.read_csv(ASSETS / "yolo26s_history.csv")
    fig, axes = plt.subplots(1, 3, figsize=(11.6, 3.1))
    for ax, key, label, color in zip(axes, ["train_box_loss", "train_cls_loss", "train_l1_loss"],
            ["Box loss", "Classification loss", "L1 loss"], [PURPLE, "#277a9b", "#d38437"]):
        ax.plot(history.epoch, history[key], color=color, lw=1.7)
        ax.set(title=label, xlabel="Epoch", ylabel="Loss")
        ax.grid(alpha=0.18)
    fig.suptitle("YOLO26 Small · training loss · một lần chạy 100 epoch", fontsize=13, y=1.03)
    fig.tight_layout()
    save_figure(fig, "yolo_training_losses.png")

    fig, ax = plt.subplots(figsize=(11.6, 3.4))
    for key, label, color in [("val_map50", "Validation mAP50", PURPLE),
                              ("val_map50_95", "Validation mAP50–95", "#277a9b")]:
        ax.plot(history.epoch, history[key] * 100, label=label, color=color, lw=1.8)
    ax.set(xlabel="Epoch", ylabel="mAP (%)", ylim=(0, 100), xlim=(1, 100),
           title="YOLO26 Small · validation theo epoch · cùng dữ liệu và cấu hình")
    ax.legend(loc="lower right")
    ax.grid(alpha=0.18)
    fig.tight_layout()
    save_figure(fig, "yolo_validation_metrics.png")

    per_class = pd.read_csv(ASSETS / "yolo26s_per_class.csv").nsmallest(5, "AP50")
    labels = {"423a": "423a · Người đi bộ sang ngang-1", "420": "420 · Bắt đầu khu đông dân cư",
              "421": "421 · Kết thúc khu đông dân cư", "124b": "124b · Cấm ô tô quay đầu xe",
              "103b": "103b · Cấm ô tô rẽ phải"}
    fig, ax = plt.subplots(figsize=(11.6, 3.5))
    y = list(range(5))
    bars = ax.barh(y, per_class.AP50 * 100, color=PURPLE, height=0.58)
    ax.set_yticks(y, [labels[r.class_name.split("-")[0]] + f" (n={r.instances})" for r in per_class.itertuples()])
    ax.bar_label(bars, labels=[f"{v * 100:.1f}%" for v in per_class.AP50], padding=5, fontsize=10)
    ax.axvline(89.2, color="#277a9b", ls="--", lw=1.5, label="mAP50 toàn bộ: 89,2%")
    ax.invert_yaxis()
    ax.set(xlim=(0, 105), xlabel="AP50 (%)", title="YOLO26 Small · 5 lớp AP50 thấp nhất · validation best.pt")
    ax.legend(loc="lower right", fontsize=9)
    ax.grid(axis="x", alpha=0.18)
    ax.set_axisbelow(True)
    fig.tight_layout()
    save_figure(fig, "yolo_low_ap_classes.png")

    diagram("model_families.png", [
        ["Crop theo nhãn", "ResNet-50\nCNN + residual", "Một lớp biển báo"],
        ["Ảnh đầy đủ", "Backbone + FPN\n→ RPN → RoI", "Lớp + bbox\nFaster R-CNN"],
        ["Ảnh đầy đủ", "Backbone → neck\n→ head YOLO", "Lớp + bbox\nYOLO"]],
        "Ba hướng mô hình trong đề tài", "Sơ đồ nguyên lý · không thể hiện thứ hạng hoặc tốc độ đo thực tế")
    diagram("training_workflow.png", [
        ["Ảnh + nhãn\nkiểm tra split/lớp", "Chuẩn bị dữ liệu\nvà augmentation", "Train Small\n100 epoch"],
        ["Validation\nchọn checkpoint", "best.pt\nphân tích 49 lớp", "Train/test cuối\nCẦN BỔ SUNG"]],
        "Quy trình huấn luyện và đánh giá YOLO26 Small",
        "Hai hàng nối tiếp từ trái sang phải · kết quả đã lưu: train loss và validation; chưa có metric test Small")
    diagram("product_workflow.png", [
        ["Người dùng\ntải ảnh", "API nhận và\nkiểm tra ảnh", "Chuẩn bị input\ncho mô hình"],
        ["Small / best.pt\nsuy luận", "Quy đổi bbox\ntổng hợp kết quả", "JSON + giao diện\nlớp, bbox, số biển"]],
        "Workflow sản phẩm dự kiến",
        "Hai hàng nối tiếp từ trái sang phải · cần mã ứng dụng và kiểm thử thực tế để xác nhận triển khai")
    provenance_path = ASSETS / "provenance.json"
    provenance = json.loads(provenance_path.read_text(encoding="utf-8"))
    derived = {}
    for filename, inputs in {
        "yolo_training_losses.png": ["yolo26s_history.csv"],
        "yolo_validation_metrics.png": ["yolo26s_history.csv"],
        "yolo_low_ap_classes.png": ["yolo26s_per_class.csv", "yolo26s_best_validation.txt"],
        "model_families.png": ["conceptual diagram; report chapter 3"],
        "training_workflow.png": ["conceptual diagram; report chapter 4"],
        "product_workflow.png": ["proposed design; report chapter 5"],
    }.items():
        derived[filename] = {"inputs": inputs, "sha256": hashlib.sha256((ASSETS / filename).read_bytes()).hexdigest()}
    provenance["derived_assets"] = derived
    provenance["builder"] = {"path": "scripts/build_report.py", "sha256": hashlib.sha256(Path(__file__).read_bytes()).hexdigest()}
    provenance_path.write_text(json.dumps(provenance, ensure_ascii=False, indent=2), encoding="utf-8")


def soup_source():
    return BeautifulSoup(markdown.markdown(SOURCE.read_text(encoding="utf-8"), extensions=["tables", "fenced_code"]), "html.parser")


def make_html():
    soup = soup_source()
    for heading in soup.find_all("h2"):
        if heading.get_text().startswith(("CHƯƠNG", "TÀI LIỆU", "PHỤ LỤC A", "TÓM TẮT")):
            heading["class"] = "page-start"
    # Keep key comparison/configuration tables with their introduction. Story
    # does not reliably honor page-break-inside on HTML tables.
    for heading in soup.find_all("h3"):
        if heading.get_text().startswith(("3.5.", "4.2.", "4.5.", "4.6.")):
            heading["class"] = "page-start"
    for paragraph in soup.find_all("p"):
        if paragraph.get_text().startswith("Bảng các biến thể ResNet."):
            paragraph["class"] = "page-start"
    for tag in soup.find_all("img"):
        imgpath = DOCS / tag["src"]
        with Image.open(imgpath) as im:
            width, height = im.size
        scale = min(450 / width, 248 / height)
        tag["style"] = f"width:{width * scale:.1f}pt;height:{height * scale:.1f}pt"
        caption = soup.new_tag("p", attrs={"class": "caption"})
        caption.string = tag.get("alt", "")
        parent = tag.parent
        parent["class"] = "figure-image"
        parent.insert_after(caption)
    css = """
@font-face {font-family: Report; src:url(times.ttf);}
@font-face {font-family: Report; src:url(timesbd.ttf); font-weight:bold;}
@font-face {font-family: Report; src:url(timesi.ttf); font-style:italic;}
body {font-family:Report,serif; font-size:11.5pt; line-height:1.28; color:#202a35;}
h1 {font-size:24pt; line-height:1.18; color:#18324f; text-align:center; margin:44pt 0 25pt;}
h2 {font-size:16pt; color:#18324f; margin:18pt 0 10pt; page-break-after:avoid;}
h3 {font-size:13pt; color:#18324f; margin:14pt 0 7pt; page-break-after:avoid;}
h4 {font-size:12pt; color:#7255a2; margin:12pt 0 6pt; page-break-after:avoid;}
p {margin:0 0 8pt; text-align:justify;}
table {border-collapse:collapse; width:100%; margin:10pt 0 12pt; font-size:9pt; line-height:1.17; page-break-inside:avoid;}
th,td {border:0.6pt solid #c9d1db; padding:5pt; vertical-align:top;}
th {color:#18324f; font-weight:bold;}
tr {page-break-inside:avoid;}
a {color:#375f8a; text-decoration:none;}
code {font-family:Report,serif; font-size:10pt; color:#384b65;}
ul,ol {margin:4pt 0 10pt; padding-left:19pt;}
li {margin-bottom:4pt;}
.page-start {page-break-before:always;}
.figure-image {text-align:center; margin:10pt 0 3pt; page-break-after:avoid;}
.caption {font-size:9.5pt; font-style:italic; color:#546171; text-align:center; margin-bottom:12pt;}
"""
    html = "<!doctype html><html lang='vi'><head><meta charset='utf-8'><title>Báo cáo Nhóm 11</title><style>" + css + "</style></head><body>" + str(soup) + "</body></html>"
    portable = BeautifulSoup(html, "html.parser")
    for image in portable.find_all("img"):
        image["src"] = "data:image/png;base64," + base64.b64encode((DOCS / image["src"]).read_bytes()).decode()
    # Browsers use Times New Roman if the local archive-only font filenames do not resolve.
    portable.style.string = re.sub(r"@font-face\s*\{[^}]*\}", "", css) + "\nbody {font-family:'Times New Roman',serif;} @media print {body{margin:0;} @page{size:A4;margin:20mm;}}"
    (OUTPUT / f"{NAME}.html").write_text(str(portable), encoding="utf-8")
    return html, css


def hyperlink(paragraph, text, url):
    from docx.opc.constants import RELATIONSHIP_TYPE as RT
    rid = paragraph.part.relate_to(url, RT.HYPERLINK, is_external=True)
    link = OxmlElement("w:hyperlink")
    link.set(qn("r:id"), rid)
    run = OxmlElement("w:r")
    props = OxmlElement("w:rPr")
    color = OxmlElement("w:color")
    color.set(qn("w:val"), "375F8A")
    props.append(color)
    run.append(props)
    node = OxmlElement("w:t")
    node.text = text
    run.append(node)
    link.append(run)
    paragraph._p.append(link)


def inline(paragraph, node, bold=False, italic=False, code=False):
    if isinstance(node, NavigableString):
        run = paragraph.add_run(str(node))
        run.bold, run.italic = bold, italic
        if code:
            run.font.name = "Consolas"
            run.font.size = Pt(9)
        return
    if not isinstance(node, Tag):
        return
    if node.name == "a":
        hyperlink(paragraph, node.get_text(), node.get("href", ""))
        return
    if node.name == "br":
        paragraph.add_run().add_break()
        return
    for child in node.children:
        inline(paragraph, child, bold or node.name in ("strong", "b"), italic or node.name in ("em", "i"), code or node.name == "code")


def add_field(paragraph, kind):
    fld = OxmlElement("w:fldSimple")
    fld.set(qn("w:instr"), kind)
    paragraph._p.append(fld)


def make_docx():
    document = Document()
    section = document.sections[0]
    section.page_width, section.page_height = Cm(21), Cm(29.7)
    section.top_margin, section.bottom_margin = Cm(2), Cm(2)
    section.left_margin, section.right_margin = Cm(2.3), Cm(1.8)
    normal = document.styles["Normal"]
    normal.font.name = "Times New Roman"
    normal.font.size = Pt(12)
    normal.paragraph_format.line_spacing = 1.25
    normal.paragraph_format.space_after = Pt(7)
    for style_name, size in [("Title", 23), ("Heading 1", 16), ("Heading 2", 13), ("Heading 3", 12)]:
        style = document.styles[style_name]
        style.font.name = "Times New Roman"
        style.font.size = Pt(size)
        style.font.color.rgb = RGBColor.from_string("18324F")
        style.font.bold = True
    document.styles["Caption"].font.name = "Times New Roman"
    document.styles["Caption"].font.size = Pt(10)
    document.styles["Caption"].font.italic = True
    header = section.header.paragraphs[0]
    header.add_run("NHÓM 11 · VR-TSD DETECTION").font.size = Pt(9)
    header.alignment = WD_ALIGN_PARAGRAPH.RIGHT
    footer = section.footer.paragraphs[0]
    footer.alignment = WD_ALIGN_PARAGRAPH.CENTER
    add_field(footer, "PAGE")

    for node in soup_source().children:
        if not isinstance(node, Tag):
            continue
        if re.fullmatch("h[1-4]", node.name):
            text = node.get_text()
            if node.name == "h1":
                p = document.add_paragraph(style="Title")
                p.alignment = WD_ALIGN_PARAGRAPH.CENTER
            else:
                p = document.add_paragraph(style=f"Heading {int(node.name[1]) - 1}")
                if node.name == "h2" and text.startswith(("CHƯƠNG", "TÀI LIỆU", "PHỤ LỤC", "TÓM TẮT")):
                    p.paragraph_format.page_break_before = True
            inline(p, node)
        elif node.name == "p":
            image = node.find("img")
            if image:
                path = DOCS / image["src"]
                with Image.open(path) as im:
                    w, h = im.size
                width_cm = min(16.5, 9.8 * w / h)
                p = document.add_paragraph()
                p.alignment = WD_ALIGN_PARAGRAPH.CENTER
                p.paragraph_format.keep_with_next = True
                p.add_run().add_picture(str(path), width=Cm(width_cm))
                caption = document.add_paragraph(image.get("alt", ""), style="Caption")
                caption.alignment = WD_ALIGN_PARAGRAPH.CENTER
            else:
                p = document.add_paragraph()
                p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
                inline(p, node)
        elif node.name == "table":
            trs = node.find_all("tr")
            table = document.add_table(rows=0, cols=len(trs[0].find_all(["th", "td"], recursive=False)))
            table.style = "Table Grid"
            for idx, tr in enumerate(trs):
                cells = table.add_row().cells
                for cell, content in zip(cells, tr.find_all(["th", "td"], recursive=False)):
                    p = cell.paragraphs[0]
                    p.paragraph_format.line_spacing = 1.05
                    p.paragraph_format.space_after = Pt(4)
                    inline(p, content, bold=idx == 0)
                    for run in p.runs:
                        run.font.size = Pt(9)
                    if idx == 0:
                        shade = OxmlElement("w:shd")
                        shade.set(qn("w:fill"), "E9EDF3")
                        cell._tc.get_or_add_tcPr().append(shade)
                props = table.rows[-1]._tr.get_or_add_trPr()
                props.append(OxmlElement("w:cantSplit"))
                if idx == 0:
                    props.append(OxmlElement("w:tblHeader"))
            document.add_paragraph().paragraph_format.space_after = Pt(1)
        elif node.name in ("ul", "ol"):
            for number, item in enumerate(node.find_all("li", recursive=False), 1):
                if node.name == "ul":
                    p = document.add_paragraph(style="List Bullet")
                else:
                    p = document.add_paragraph()
                    p.paragraph_format.left_indent = Cm(.55)
                    p.paragraph_format.first_line_indent = Cm(-.55)
                    p.add_run(f"{number}. ")
                inline(p, item)
        elif node.name == "pre":
            document.add_paragraph(node.get_text())
    document.core_properties.title = "Phát triển hệ thống phát hiện và nhận diện biển báo giao thông"
    document.core_properties.author = "Nhóm 11"
    document.core_properties.subject = "Phân tích và nhận dạng mẫu"
    document.save(OUTPUT / f"{NAME}.docx")


def make_pdf(html):
    archive = pymupdf.Archive(str(DOCS))
    archive.add("C:/Windows/Fonts")
    story = pymupdf.Story(html, archive=archive)
    page = pymupdf.paper_rect("a4")
    content = pymupdf.Rect(58, 54, page.width - 52, page.height - 55)
    positions = []

    def rectfn(rect_num, filled):
        if rect_num > 100:
            raise RuntimeError("Unexpected pagination overflow: check oversized tables/images")
        return page, content, None

    def positionfn(pos):
        if pos.heading and pos.open_close & 1:
            positions.append((pos.heading, pos.text, pos.page_num))

    pdf = story.write_with_links(rectfn, positionfn=positionfn)
    # Story's first-level title and h2 chapters map to PDF outline levels.
    toc = []
    for level, title, page_num in positions:
        if level in (1, 2):
            toc.append([1 if level == 1 else 2, title, page_num])
    if toc:
        pdf.set_toc(toc)
    for i, pg in enumerate(pdf):
        if i:
            pg.insert_text((58, 31), "NHOM 11 | VR-TSD DETECTION", fontsize=8, color=(0.38, 0.43, 0.49))
        pg.insert_text((page.width / 2 - 3, page.height - 25), str(i + 1),
                       fontsize=9, color=(0.35, 0.4, 0.46))
    pdf.set_metadata({"title": "Báo cáo cuối kỳ Nhóm 11 — VR-TSD Detection", "author": "Nhóm 11",
                      "subject": "Bản biên soạn theo output đã lưu, ngày 20/12/2026"})
    pdf.save(OUTPUT / f"{NAME}.pdf", garbage=4, deflate=True)
    pdf.close()


def verify_and_package():
    source_text = SOURCE.read_text(encoding="utf-8")
    local_links = []
    for match in re.finditer(r"\]\(([^)]+)\)", source_text):
        target = match[1]
        if not re.match(r"[a-z]+://", target):
            assert (DOCS / target).exists(), f"Missing link: {target}"
            local_links.append(target)
    manifest = json.loads((ASSETS / "provenance.json").read_text(encoding="utf-8"))
    for name, info in manifest["sources"].items():
        assert hashlib.sha256((ROOT / "notebooks" / name).read_bytes()).hexdigest() == info["sha256"]
    pdf = pymupdf.open(OUTPUT / f"{NAME}.pdf")
    all_text = re.sub(r"\s+", " ", "\n".join(p.get_text() for p in pdf))
    for text in ["CHƯƠNG 1.", "CHƯƠNG 6.", "89,2%", "72,1%", "VRSTDv26s_Best", "PHỤ LỤC B."]:
        assert text in all_text, f"Missing PDF text: {text}"
    assert "\ufffd" not in all_text, "Replacement character in PDF"
    document = Document(OUTPUT / f"{NAME}.docx")
    assert len(document.inline_shapes) == len(soup_source().find_all("img")) == 9
    pdf_pages = len(pdf)
    review = {"date": "2026-12-20", "pdf_pages": pdf_pages, "pdf_embedded_images": sum(len(p.get_images()) for p in pdf),
        "docx_images": len(document.inline_shapes), "docx_tables": len(document.tables),
        "local_links_checked": len(local_links), "source_notebook_hashes_unchanged": True,
        "yolo_history_rows": len(pd.read_csv(ASSETS / "yolo26s_history.csv")),
        "yolo_per_class_rows": len(pd.read_csv(ASSETS / "yolo26s_per_class.csv")),
        "baseline_available": False, "small_final_test_available": False,
        "application_runtime_verified": False, "pdf_visual_review": "pending"}
    preview_pages = sorted(set([0, 1] + [p[2] - 1 for p in pdf.get_toc() if p[1].startswith("CHƯƠNG")]))
    preview_dir = OUTPUT / "review_previews"
    preview_dir.mkdir(exist_ok=True)
    for number in preview_pages:
        pdf[number].get_pixmap(matrix=pymupdf.Matrix(1.0, 1.0)).save(preview_dir / f"page_{number + 1:02d}.png")
    # A single contact sheet makes the page hierarchy easy to inspect.
    thumbs = []
    for i in range(pdf_pages):
        pix = pdf[i].get_pixmap(matrix=pymupdf.Matrix(.42, .42), alpha=False)
        im = Image.frombytes("RGB", (pix.width, pix.height), pix.samples)
        thumbs.append(im)
    tw, th = thumbs[0].size
    sheet = Image.new("RGB", (tw * 4, (th + 22) * ((len(thumbs) + 3) // 4)), "#d8dde5")
    from PIL import ImageDraw
    draw = ImageDraw.Draw(sheet)
    for i, thumb in enumerate(thumbs):
        x, y = (i % 4) * tw, (i // 4) * (th + 22)
        sheet.paste(thumb, (x, y))
        draw.text((x + 8, y + th + 3), f"Page {i + 1}", fill="#18324f")
    sheet.save(preview_dir / "contact_sheet.png")
    pdf.close()
    (OUTPUT / "review.json").write_text(json.dumps(review, ensure_ascii=False, indent=2), encoding="utf-8")
    for name in [SOURCE.name, "BAO_CAO_DOI_CHIEU.md", "DE_CUONG_TRINH_BAY.md"]:
        shutil.copyfile(DOCS / name, OUTPUT / name)
    shutil.copytree(ASSETS, OUTPUT / "report_assets", dirs_exist_ok=True)
    zip_path = ROOT / "reports" / "BAO_CAO_CUOI_KY_NHOM_11_2026-12-20.zip"
    with zipfile.ZipFile(zip_path, "w", zipfile.ZIP_DEFLATED) as zipped:
        for path in sorted(OUTPUT.rglob("*")):
            if path.is_file() and "review_previews" not in path.parts:
                zipped.write(path, path.relative_to(OUTPUT))
    print(json.dumps(review, ensure_ascii=False, indent=2))
    print("Exported:", OUTPUT)
    print("Package:", zip_path)


if __name__ == "__main__":
    figures()
    html, css = make_html()
    make_docx()
    make_pdf(html)
    verify_and_package()
