import fitz  # PyMuPDF
import re
import json
import os

# 1) Extraer texto estructurado del PDF con metadatos (SIN CAMBIOS)
def extract_structured_text_from_pdf(pdf_path, min_title_font_size=14):
    """
    Extrae bloques de texto con metadatos como font size.
    Retorna una lista de dicts: [{'text': 'texto', 'font_size': max_size_en_bloque, 'is_upper': True/False, 'page': num}]
    """
    structured_text = []
    with fitz.open(pdf_path) as doc:
        for page_num, page in enumerate(doc, start=1):
            blocks = page.get_text("dict")["blocks"]
            for block in blocks:
                if "lines" in block:  # Solo bloques con texto
                    block_text = ""
                    max_font_size = 0
                    for line in block["lines"]:
                        for span in line["spans"]:
                            text = span["text"].strip()
                            if text:
                                block_text += text + " "
                                max_font_size = max(max_font_size, span["size"])
                    if block_text.strip():
                        is_upper = block_text.strip().isupper()
                        structured_text.append({
                            "text": block_text.strip(),
                            "font_size": round(max_font_size, 2),
                            "is_upper": is_upper,
                            "page": page_num
                        })
    return structured_text

# 2) Extraer TÍTULOS Y ARTÍCULOS basados en heurísticas (VERSIÓN MEJORADA)
def extract_title_and_articles(structured_text, min_title_font_size=14):
    """
    Clasifica bloques de texto para extraer el título principal y los artículos.
    - Título principal: Se construye a partir de textos grandes o en mayúsculas antes del primer capítulo o artículo.
    - Artículos: Se identifican con una expresión regular y se agrupa su contenido.
    """
    main_title_parts = []
    articles = []
    current_article = None
    in_title_section = True

    # Regex mejorada para capturar "Artículo X." y el resto de la línea.
    article_pattern = r"^(Artículo\s+\d+\.?)\s*(.*)"

    for block in structured_text:
        text = block["text"].strip()
        match = re.match(article_pattern, text, re.IGNORECASE)

        if match:
            in_title_section = False
            if current_article:
                articles.append(current_article)

            title = match.group(1).strip()
            if not title.endswith('.'):
                title += '.'
            
            content = match.group(2).strip()
            
            current_article = {
                "Titulo": title,
                "Contenido": content
            }
        elif "Capítulo" in text and not current_article:
            in_title_section = False
        elif current_article:
            # Añade el bloque de texto actual al contenido del artículo
            current_article["Contenido"] += " " + text
        elif in_title_section:
            # Lógica para construir el título principal
            if (block["font_size"] > min_title_font_size or block["is_upper"]) and text:
                is_duplicate = any(text in part or part in text for part in main_title_parts)
                if not is_duplicate:
                    main_title_parts.append(text)

    if current_article:
        articles.append(current_article)

    for art in articles:
        art["Contenido"] = " ".join(art["Contenido"].split())

    main_title = " ".join(main_title_parts).strip() if main_title_parts else "Título principal no encontrado"

    return {
        "Main_Title": main_title,
        "Articles": articles
    }

# 3) Guardar en JSON (SIN CAMBIOS)
def save_to_json(data, output_file="articulos.json"):
    with open(output_file, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=4)

# BLOQUE MAIN PARA EJECUTAR
if __name__ == "__main__":
    pdf_path = "Anexo II.pdf"  # Reemplaza con tu ruta
    structured_text = extract_structured_text_from_pdf(pdf_path, min_title_font_size=14)
    data = extract_title_and_articles(structured_text, min_title_font_size=14)
    save_to_json(data)
    print("Extracción completada. Revisa articulos.json")