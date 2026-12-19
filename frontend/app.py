
import streamlit as st
import hashlib
import requests

from pathlib import Path
from services.api_client import predict_image
from components.result_display import display_prediction_result
from PIL import Image, UnidentifiedImageError

MAX_FILE_SIZE = 10 * 1024 * 1024  # 10 MB

def validate_image(uploaded_file):
    try:
        image = Image.open(uploaded_file)
        image.verify()

        uploaded_file.seek(0)

        return True

    except (UnidentifiedImageError, OSError, ValueError):
        uploaded_file.seek(0)
        return False

def load_css():
    css_file = Path(__file__).parent / "public" / "assets" / "style.css"

    if not css_file.exists():
        return

    with open(css_file, "r", encoding="utf-8") as file:
        st.markdown(
            f"<style>{file.read()}</style>",
            unsafe_allow_html=True
        )


# ==========================================
# CẤU HÌNH TRANG
# ==========================================

st.set_page_config(
    page_title="VR-TSD Detection",
    layout="wide"
)

load_css()


# ==========================================
# HEADER
# ==========================================

st.title("VR-TSD Detection")

st.caption(
    "Hệ thống nhận diện và phân loại biển báo giao thông Việt Nam "
    "bằng trí tuệ nhân tạo."
)

st.divider()



# ==========================================
# KHU VỰC TẢI ẢNH ĐẦU VÀO
# ==========================================

with st.container(border=True):

    st.subheader("Tải ảnh đầu vào")

    st.caption(
        "Chọn một hình ảnh chứa biển báo giao thông để hệ thống phân tích."
    )

    uploaded_file = st.file_uploader(
        "Chọn hình ảnh",
        type=["jpg", "jpeg", "png"],
        accept_multiple_files=False
    )

    st.caption(
        "Định dạng hỗ trợ: JPG, JPEG, PNG · Dung lượng tối đa: 10 MB"
    )




# ==========================================
# NHẬN DIỆN
# ==========================================

if uploaded_file is not None:

    current_image_hash = hashlib.sha256(
        uploaded_file.getvalue()
    ).hexdigest()

    previous_image_hash = st.session_state.get(
        "uploaded_image_hash"
    )

    if current_image_hash != previous_image_hash:
        st.session_state.pop("prediction_result", None)
        st.session_state["uploaded_image_hash"] = current_image_hash

    if uploaded_file.size > MAX_FILE_SIZE:
        st.session_state.pop("prediction_result", None)
        st.error(
            "Dung lượng ảnh vượt quá giới hạn 10 MB. "
            "Vui lòng chọn ảnh khác."
        )

    elif not validate_image(uploaded_file):
        st.session_state.pop("prediction_result", None)
        st.error(
            "File không phải ảnh hợp lệ hoặc ảnh bị lỗi. "
            "Vui lòng chọn ảnh JPG, JPEG hoặc PNG khác."
        )

    else:
        
        # Hiển thị ảnh đầu vào trong khu vực xem trước

        st.divider()

        st.subheader("Xem trước hình ảnh")

        st.caption(
            f"Tên tệp: {uploaded_file.name}"
        )

        # Căn giữa ảnh và giới hạn chiều rộng hiển thị

        left_col, image_col, right_col = st.columns([1, 2, 1])

        with image_col:
            st.image(
                uploaded_file,
                use_container_width=True
            )


        if st.button(
            "Bắt đầu nhận diện",
            type="primary",
            use_container_width=True
        ):
            try:
                with st.spinner("Đang phân tích hình ảnh..."):
                    result = predict_image(uploaded_file)

                if result["success"]:
                    st.session_state["prediction_result"] = result["data"]
                    st.success("Nhận diện hoàn tất.")
                else:
                    st.session_state.pop("prediction_result", None)
                    st.error(result["message"])

            except requests.exceptions.ConnectionError:
                st.session_state.pop("prediction_result", None)

                st.error(
                    "Không thể kết nối đến hệ thống nhận diện. "
                    "Vui lòng kiểm tra Backend FastAPI."
                )

            except requests.exceptions.Timeout:
                st.session_state.pop("prediction_result", None)

                st.error(
                    "Hệ thống xử lý quá lâu. "
                    "Vui lòng thử lại sau."
                )

            except requests.exceptions.HTTPError as error:

                st.session_state.pop("prediction_result", None)

                st.error(
                    f"Nhận diện thất bại: {error}"
                )

            except requests.exceptions.RequestException:

                st.session_state.pop("prediction_result", None)

                st.error(
                    "Đã xảy ra lỗi khi gửi yêu cầu nhận diện. "
                    "Vui lòng thử lại."
                )

            except Exception:
                st.session_state.pop("prediction_result", None)

                st.error(
                    "Đã xảy ra lỗi trong quá trình nhận diện."
                )

else:
    st.session_state.pop("prediction_result", None)
    st.session_state.pop("uploaded_image_hash", None)


# ==========================================
# HIỂN THỊ KẾT QUẢ
# ==========================================

if "prediction_result" in st.session_state:

    display_prediction_result(
        st.session_state["prediction_result"]
    )

elif uploaded_file is None:

    st.info(
        "Chưa có hình ảnh. Vui lòng tải ảnh lên để tiếp tục."
    )
