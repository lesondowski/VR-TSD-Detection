
import base64

import streamlit as st
import pandas as pd


def decode_image(base64_data):
    """
    Giải mã ảnh từ Base64 Data URL thành bytes.
    """

    image_data = base64_data.split(",", 1)[1]

    return base64.b64decode(image_data)


def display_prediction_result(data):
    """
    Hiển thị kết quả nhận diện biển báo giao thông.
    """

    # ==========================================
    # THỐNG KÊ TỔNG QUAN
    # ==========================================

    st.divider()
    st.header("Kết quả nhận diện")

    total_detections = data["total_detections"]
    class_counts = data["class_counts"]

    total_classes = len(class_counts)

    col1, col2 = st.columns(2)

    col1.metric(
        "Tổng số biển báo",
        total_detections
    )

    col2.metric(
        "Số loại biển báo",
        total_classes
    )

    # ==========================================
    # HIỂN THỊ HÌNH ẢNH
    # ==========================================

    st.subheader("Hình ảnh kết quả")

    original_image = decode_image(
        data["images"]["original"]
    )

    annotated_image = decode_image(
        data["images"]["annotated"]
    )

    col1, col2 = st.columns(2)

    with col1:
        st.image(
            original_image,
            caption="Ảnh gốc",
            use_container_width=True
        )

    with col2:
        st.image(
            annotated_image,
            caption="Ảnh sau nhận diện",
            use_container_width=True
        )

    st.download_button(
        label="Tải ảnh kết quả",
        data=annotated_image,
        file_name="traffic_sign_detection.jpg",
        mime="image/jpeg",
        use_container_width=True
    )

    # ==========================================
    # THỐNG KÊ THEO TỪNG LOẠI BIỂN BÁO
    # ==========================================

    st.subheader("Thống kê theo loại biển báo")

    if class_counts:

        statistics = [
            {
                "Tên biển báo": class_name,
                "Số lượng": count
            }
            for class_name, count in class_counts.items()
        ]

        st.dataframe(
            pd.DataFrame(statistics),
            use_container_width=True,
            hide_index=True
        )

    else:

        st.info("Không phát hiện biển báo giao thông trong ảnh.")

  
    # ==========================================
    # CHI TIẾT TỪNG BIỂN BÁO
    # ==========================================

    st.subheader("Chi tiết nhận diện")

    if data["detections"]:

        detection_rows = []

        for index, detection in enumerate(
            data["detections"],
            start=1
        ):

            bbox = detection["bbox"]

            detection_rows.append({
                "STT": index,
                "Tên biển báo": detection["class_name"],
                "Độ tin cậy (%)": round(
                    detection["confidence"] * 100, 2
                ),
                "X1": bbox["x1"],
                "Y1": bbox["y1"],
                "X2": bbox["x2"],
                "Y2": bbox["y2"]
            })

        detection_df = pd.DataFrame(detection_rows)

        st.dataframe(
            detection_df,
            use_container_width=True,
            hide_index=True
        )

    else:
        st.info("Không có dữ liệu nhận diện để hiển thị.")

