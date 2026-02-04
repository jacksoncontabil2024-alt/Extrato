
import streamlit as st
import os
from converter import converter_pdfs

st.set_page_config(page_title="PDF → Excel Contábil", layout="centered")
st.title("Conversor de Extratos Bancários PDF → Excel")

uploaded_files = st.file_uploader(
    "Envie um ou mais extratos em PDF",
    type=["pdf"],
    accept_multiple_files=True
)

if uploaded_files:
    caminhos = []
    os.makedirs("uploads", exist_ok=True)

    for file in uploaded_files:
        caminho = os.path.join("uploads", file.name)
        with open(caminho, "wb") as f:
            f.write(file.read())
        caminhos.append(caminho)

    if st.button("Converter"):
        try:
            resultados = converter_pdfs(caminhos)
            for r in resultados:
                with open(r, "rb") as f:
                    st.download_button(
                        label=f"Baixar {os.path.basename(r)}",
                        data=f,
                        file_name=os.path.basename(r),
                        mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"
                    )
        except Exception as e:
            st.error(str(e))
