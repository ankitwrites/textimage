import streamlit as st
from PIL import Image
from pathlib import Path

from engine import load_img, get_img_info

st.set_page_config(
    page_title = "Text Portrait",
    layout = "wide"
)

st.title("Text Portrait")

st.write(
    "Upload any photograph to begin creating",
    "a multilingual typography network"
)

uploaded_file = st.file_uploader(
    "Upload your photograph",
    type=["jpg", "jpeg", "png", "webp"]
)

if uploaded_file is not None:
    try:
        image = load_img(uploaded_file)
        info = get_img_info(image)
        st.success("IMAGE UPLOADED SUCCESSFULLY")

        col1, col2 = st.columns(2)

        with col1:
            st.subheader("Original Photograph")
            st.image(
                image,
                use_container_width=True
            )

        with col2:
            st.subheader("Image Information")
            st.write(f"Width: {info['width']} px")
            st.write(f"Width: {info['height']} px")
            st.write(f"Width: {info['aspect_ratio']}")
            st.write("Format: RGB")

    except Exception as error:
        st.error(str(error))

else:
    st.info("Upload a photograph to get started")