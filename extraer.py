import fitz  # PyMuPDF
import re
import json
import os

# -------------------------------
# 1) Extraer texto desde el PDF
# -------------------------------
def extract_text_from_pdf(pdf_path):
    text = ""
    with fitz.open(pdf_path) as doc:
        for page in doc:
            text += page.get_text("text")
    return text

# -------------------------------
# 2) Extraer ARTÍCULOS (título + contenido)
# -------------------------------
def extract_articles(text):
    """
    Devuelve una lista de dicts: [{"Titulo": "...", "Contenido": "..."}, ...]
    """
    articles = []
    # Detecta "Artículo N." seguido de su bloque hasta el próximo "Artículo" o fin
    pattern = r"(Artículo\s+\d+\.[^\n]*)([\s\S]*?)(?=Artículo\s+\d+\.|$)"
    matches = re.findall(pattern, text, re.IGNORECASE)

    for titulo, contenido in matches:
        
        articles.append({
            "Titulo": titulo.strip(),
            "Contenido": contenido.strip()
        })
    return articles

# -------------------------------
# 3) Guardar en JSON
# -------------------------------
def save_to_json(articles, output_file="articulos.json"):
    with open(output_file, "w", encoding="utf-8") as f:
        json.dump(articles, f, ensure_ascii=False, indent=2)
    print(f"✅ JSON guardado en: {output_file}")


# -------------------------------
# 4) Programa principal
# -------------------------------
if __name__ == "__main__":
    # Ruta absoluta (ajustala si tu archivo está en otro lado)
    pdf_file = r"C:\Users\Atencion online 2\Desktop\script-rm\Anexo II.pdf"

    if not os.path.exists(pdf_file):
        print(f"❌ No se encontró el archivo: {pdf_file}")
    else:
        text = extract_text_from_pdf(pdf_file)
        articles = extract_articles(text)

        if articles:
            save_to_json(articles, "articulos.json")
        else:
            print("⚠️ No se encontraron artículos en el PDF.")
