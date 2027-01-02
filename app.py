import streamlit as st
from PIL import Image
from io import BytesIO
from pathlib import Path

from engine import load_img, get_img_info, generate_text_portrait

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
        st.subheader("Original Photograph")
        st.image(image, width=350)
        info = get_img_info(image)
        st.success("IMAGE UPLOADED SUCCESSFULLY")

        st.write(f"Dimensions: {info['width']} x {info['height']}")

        st.divider()

        st.subheader("Generation Settings")

        cell_width = st.slider(
            "Text Density",
            min_value=24,
            max_value=60,
            value=36
        )

        cell_height = st.slider(
            "Vertical Spacing",
            min_value=14,
            max_value=30,
            value=20
        )

        brightness = st.slider(
            "Brightness",
            min_value=1.0,
            max_value=2.0,
            value=1.4,
            step=0.1
        )

        detail_strength = st.slider(
            "Facial Detail",
            min_value=0.0,
            max_value=2.0,
            value=1.2,
            step=0.1
        )

        if st.button("Generate Text Portrait"):

            with st.spinner("Creating your artwork..."):

                result = generate_text_portrait(
                    uploaded_file,
                    cell_width=cell_width,
                    cell_height=cell_height,
                    brightness_boost=brightness,
                    detail_strength=detail_strength
                )

                st.success("Portrait generated!")

                st.subheader("Your Text Portrait")

                st.image(
                    result,
                    use_container_width=True
                )

                buffer = BytesIO()

                result.save(buffer, format="PNG")

                st.download_button(
                    "Download Text Portrait",
                    data=buffer.getvalue(),
                    file_name="text_portrait.png",
                    mime="image/png"
                )

    except Exception as error:
        st.error(str(error))

else:
    st.info("Upload a photograph to get started")