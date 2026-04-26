from pathlib import Path
from textwrap import wrap
from xml.sax.saxutils import escape
from zipfile import ZipFile, ZIP_DEFLATED


def wants_document(query: str):
    text = query.lower()
    action_words = ("create", "make", "generate", "export", "download", "save")
    doc_words = ("pdf", "word", "docx", "document", "file")

    if not any(word in text for word in action_words):
        return None
    if not any(word in text for word in doc_words):
        return None

    if "word" in text or "docx" in text or ".doc" in text:
        return "docx"
    return "pdf"


def create_document(content: str, output_dir: Path, base_name: str, file_type: str):
    output_dir.mkdir(parents=True, exist_ok=True)

    if file_type == "docx":
        file_path = output_dir / f"{base_name}.docx"
        create_docx(content, file_path)
    else:
        file_path = output_dir / f"{base_name}.pdf"
        create_pdf(content, file_path)

    return file_path


def create_docx(content: str, file_path: Path):
    paragraphs = "\n".join(build_docx_paragraphs(content))

    document_xml = f"""<?xml version="1.0" encoding="UTF-8" standalone="yes"?>
<w:document xmlns:w="http://schemas.openxmlformats.org/wordprocessingml/2006/main">
  <w:body>
    {paragraphs}
    <w:sectPr>
      <w:pgSz w:w="12240" w:h="15840"/>
      <w:pgMar w:top="1440" w:right="1440" w:bottom="1440" w:left="1440"/>
    </w:sectPr>
  </w:body>
</w:document>"""

    content_types = """<?xml version="1.0" encoding="UTF-8" standalone="yes"?>
<Types xmlns="http://schemas.openxmlformats.org/package/2006/content-types">
  <Default Extension="rels" ContentType="application/vnd.openxmlformats-package.relationships+xml"/>
  <Default Extension="xml" ContentType="application/xml"/>
  <Override PartName="/word/document.xml" ContentType="application/vnd.openxmlformats-officedocument.wordprocessingml.document.main+xml"/>
</Types>"""

    rels = """<?xml version="1.0" encoding="UTF-8" standalone="yes"?>
<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">
  <Relationship Id="rId1" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/officeDocument" Target="word/document.xml"/>
</Relationships>"""

    with ZipFile(file_path, "w", ZIP_DEFLATED) as docx:
        docx.writestr("[Content_Types].xml", content_types)
        docx.writestr("_rels/.rels", rels)
        docx.writestr("word/document.xml", document_xml)


def build_docx_paragraphs(content: str):
    raw_lines = [line.strip() for line in content.splitlines()]
    lines = [line for line in raw_lines if line]
    if not lines:
        lines = ["Generated Document"]

    paragraphs = []
    title_used = False

    for index, line in enumerate(lines):
        if not title_used and is_title_line(line, index):
            paragraphs.append(docx_paragraph(line, style="title"))
            title_used = True
            continue

        if title_used and index <= 2 and looks_like_contact_line(line):
            paragraphs.append(docx_paragraph(line, style="contact"))
            continue

        if is_bullet_line(line):
            paragraphs.append(docx_paragraph(clean_bullet(line), style="bullet"))
            continue

        if is_section_heading(line):
            paragraphs.append(docx_paragraph(line, style="heading"))
            continue

        paragraphs.append(docx_paragraph(line, style="body"))

    return paragraphs


def docx_paragraph(text: str, style: str):
    text = escape(text)

    if style == "title":
        return f"""
<w:p>
  <w:pPr><w:jc w:val="center"/><w:spacing w:after="80"/></w:pPr>
  <w:r><w:rPr><w:b/><w:sz w:val="34"/><w:color w:val="111827"/><w:rFonts w:ascii="Aptos Display" w:hAnsi="Aptos Display"/></w:rPr><w:t>{text}</w:t></w:r>
</w:p>"""

    if style == "contact":
        return f"""
<w:p>
  <w:pPr><w:jc w:val="center"/><w:spacing w:after="220"/></w:pPr>
  <w:r><w:rPr><w:sz w:val="18"/><w:color w:val="475569"/><w:rFonts w:ascii="Aptos" w:hAnsi="Aptos"/></w:rPr><w:t>{text}</w:t></w:r>
</w:p>"""

    if style == "heading":
        return f"""
<w:p>
  <w:pPr>
    <w:spacing w:before="220" w:after="80"/>
    <w:pBdr><w:bottom w:val="single" w:sz="8" w:space="1" w:color="CBD5E1"/></w:pBdr>
  </w:pPr>
  <w:r><w:rPr><w:b/><w:caps/><w:sz w:val="22"/><w:color w:val="1D4ED8"/><w:rFonts w:ascii="Aptos" w:hAnsi="Aptos"/></w:rPr><w:t>{text}</w:t></w:r>
</w:p>"""

    if style == "bullet":
        return f"""
<w:p>
  <w:pPr><w:spacing w:after="70"/><w:ind w:left="360" w:hanging="180"/></w:pPr>
  <w:r><w:rPr><w:sz w:val="21"/><w:rFonts w:ascii="Aptos" w:hAnsi="Aptos"/></w:rPr><w:t>• </w:t></w:r>
  <w:r><w:rPr><w:sz w:val="21"/><w:color w:val="111827"/><w:rFonts w:ascii="Aptos" w:hAnsi="Aptos"/></w:rPr><w:t>{text}</w:t></w:r>
</w:p>"""

    return f"""
<w:p>
  <w:pPr><w:spacing w:after="90"/><w:jc w:val="both"/></w:pPr>
  <w:r><w:rPr><w:sz w:val="21"/><w:color w:val="111827"/><w:rFonts w:ascii="Aptos" w:hAnsi="Aptos"/></w:rPr><w:t>{text}</w:t></w:r>
</w:p>"""


def is_title_line(line: str, index: int):
    return index == 0 and len(line.split()) <= 8 and not is_bullet_line(line)


def looks_like_contact_line(line: str):
    return any(token in line for token in ("@", "linkedin", "github", "+", "|"))


def is_bullet_line(line: str):
    return line.startswith(("-", "*", "•", "–"))


def clean_bullet(line: str):
    return line.lstrip("-*•– ").strip()


def is_section_heading(line: str):
    normalized = line.rstrip(":").strip()
    common_headings = {
        "summary",
        "professional summary",
        "objective",
        "experience",
        "work experience",
        "professional experience",
        "projects",
        "skills",
        "technical skills",
        "education",
        "certifications",
        "achievements",
        "responsibilities",
    }
    if normalized.lower() in common_headings:
        return True
    return normalized.isupper() and len(normalized.split()) <= 5


def create_pdf(content: str, file_path: Path):
    content = normalize_pdf_text(content)
    lines = []
    for paragraph in content.splitlines() or [""]:
        lines.extend(wrap(paragraph, width=88) or [""])

    pages = [lines[index:index + 42] for index in range(0, len(lines), 42)] or [[]]
    objects = []
    page_refs = []

    objects.append("<< /Type /Catalog /Pages 2 0 R >>")
    objects.append(None)

    for page in pages:
        stream = build_pdf_text_stream(page)
        content_id = len(objects) + 1
        objects.append(f"<< /Length {len(stream.encode('latin-1'))} >>\nstream\n{stream}\nendstream")

        page_id = len(objects) + 1
        page_refs.append(f"{page_id} 0 R")
        objects.append(
            f"<< /Type /Page /Parent 2 0 R /MediaBox [0 0 612 792] "
            f"/Resources << /Font << /F1 << /Type /Font /Subtype /Type1 /BaseFont /Helvetica >> >> >> "
            f"/Contents {content_id} 0 R >>"
        )

    objects[1] = f"<< /Type /Pages /Kids [{' '.join(page_refs)}] /Count {len(page_refs)} >>"

    offsets = []
    pdf = "%PDF-1.4\n"
    for index, obj in enumerate(objects, start=1):
        offsets.append(len(pdf.encode("latin-1")))
        pdf += f"{index} 0 obj\n{obj}\nendobj\n"

    xref_start = len(pdf.encode("latin-1"))
    pdf += f"xref\n0 {len(objects) + 1}\n0000000000 65535 f \n"
    for offset in offsets:
        pdf += f"{offset:010d} 00000 n \n"
    pdf += f"trailer\n<< /Size {len(objects) + 1} /Root 1 0 R >>\nstartxref\n{xref_start}\n%%EOF"

    file_path.write_bytes(pdf.encode("latin-1", errors="replace"))


def build_pdf_text_stream(lines):
    text_lines = ["BT", "/F1 11 Tf", "50 742 Td", "14 TL"]
    for line in lines:
        text_lines.append(f"({escape_pdf_text(line)}) Tj")
        text_lines.append("T*")
    text_lines.append("ET")
    return "\n".join(text_lines)


def escape_pdf_text(text: str):
    return text.replace("\\", "\\\\").replace("(", "\\(").replace(")", "\\)")


def normalize_pdf_text(text: str):
    replacements = {
        "\u2013": "-",
        "\u2014": "-",
        "\u2018": "'",
        "\u2019": "'",
        "\u201c": '"',
        "\u201d": '"',
        "\u2022": "-",
        "\u2026": "...",
        "\u00a0": " ",
    }
    for old, new in replacements.items():
        text = text.replace(old, new)
    return text.encode("latin-1", errors="replace").decode("latin-1")
