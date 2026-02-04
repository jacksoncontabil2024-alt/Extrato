
# ================================
# SISTEMA: Conversor de Extratos Bancários PDF -> Excel
# CORE (CLI) - Compatível com qualquer ambiente (SEM SSL)
# ================================

import os
import re
import sys
import pandas as pd

try:
    import pdfplumber
except ImportError:
    pdfplumber = None

try:
    import pytesseract
    from PIL import Image
except ImportError:
    pytesseract = None
    Image = None

OUTPUT_DIR = "outputs"
os.makedirs(OUTPUT_DIR, exist_ok=True)

def limpar_valor(valor):
    if not valor:
        return 0.0
    valor = valor.replace('R$', '').replace('.', '').replace(',', '.').strip()
    valor = valor.replace('(', '-').replace(')', '')
    try:
        return float(valor)
    except:
        return 0.0

def detectar_linhas(texto):
    linhas = texto.split('\n')
    dados = []
    for linha in linhas:
        if re.search(r'\d{2}/\d{2}/\d{4}', linha):
            data = linha[:10]
            valores = re.findall(r'R\$\s*\(?-?[\d.,]+\)?', linha)
            valor = valores[0] if len(valores) >= 1 else None
            saldo = valores[-1] if len(valores) >= 2 else None
            descricao = linha.replace(data, '')
            for v in valores:
                descricao = descricao.replace(v, '')
            dados.append({
                "Data": data,
                "Descricao": descricao.strip(),
                "Valor": limpar_valor(valor),
                "Saldo": limpar_valor(saldo)
            })
    return dados

def ler_pdf(caminho):
    if pdfplumber is None:
        raise RuntimeError("pdfplumber não instalado")
    registros = []
    with pdfplumber.open(caminho) as pdf:
        for page in pdf.pages:
            texto = page.extract_text()
            if texto and texto.strip():
                registros.extend(detectar_linhas(texto))
            else:
                if pytesseract is None:
                    raise RuntimeError("OCR não instalado")
                imagem = page.to_image(resolution=300).original
                texto_ocr = pytesseract.image_to_string(imagem, lang='por')
                registros.extend(detectar_linhas(texto_ocr))
    return registros

def normalizar_dataframe(registros):
    df = pd.DataFrame(registros)
    df['Crédito (R$)'] = df['Valor'].apply(lambda x: round(x, 2) if x > 0 else '')
    df['Débito (R$)'] = df['Valor'].apply(lambda x: round(abs(x), 2) if x < 0 else '')
    df['Saldo (R$)'] = df['Saldo'].apply(lambda x: round(x, 2))
    return df[['Data','Descricao','Crédito (R$)','Débito (R$)','Saldo (R$)']]

def converter_pdfs(caminhos):
    saidas = []
    for caminho in caminhos:
        registros = ler_pdf(caminho)
        df = normalizar_dataframe(registros)
        saida = os.path.join(OUTPUT_DIR, os.path.basename(caminho).replace('.pdf','.xlsx'))
        df.to_excel(saida, index=False)
        saidas.append(saida)
    return saidas

if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("Uso: python converter.py extrato.pdf")
        sys.exit(0)
    resultados = converter_pdfs(sys.argv[1:])
    for r in resultados:
        print("Gerado:", r)
