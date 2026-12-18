from io import BytesIO
import re
from xml.sax.saxutils import escape
from docx import Document
from pypdf import PdfReader
from reportlab.platypus import SimpleDocTemplate, Paragraph
from reportlab.lib.styles import getSampleStyleSheet

def split_text(text, size=1000, overlap=150):
    if not 0 <= overlap < size:
        raise ValueError("Invalid overlap")
    text = " ".join(text.split())
    start = 0
    while start < len(text):
        end = min(len(text), start + size)
        if end < len(text):
            cut = text.rfind(" ", start + max(size // 2, overlap + 1), end)
            if cut > start:
                end = cut
        yield text[start:end]
        if end == len(text):
            break
        start = end - overlap

def read_file(name, data):
    if len(data) > 15*1024**2:
        raise ValueError("File exceeds 15 MB.")
    try:
        if name.lower().endswith(".pdf"):
            pdf = PdfReader(BytesIO(data))
            pages = [p.extract_text() or "" for p in pdf.pages]
        elif name.lower().endswith(".docx"):
            doc = Document(BytesIO(data))
            lines = [paragraph.text for paragraph in doc.paragraphs]
            for table in doc.tables:
                for row in table.rows:
                    for cell in row.cells:
                        lines.append(cell.text)
            pages = ["\n".join(lines)]
        else:
            pages = [data.decode("utf-8-sig")]
    except Exception as exc:
        raise ValueError("Cannot read file. Use an unlocked PDF, DOCX or UTF-8 text.") from exc
    count = sum(len(p.split()) for p in pages)
    if not count:
        raise ValueError("No readable text. Run OCR on scanned pages first.")
    if sum(map(len, pages)) > 2000000:
        raise ValueError("Upload a smaller chapter (under 2 million characters).")
    return count, [(i, part) for i,p in enumerate(pages,1) for part in split_text(p)]

def passages(parts, query, limit=6):
    terms = set(re.findall(r"[^\s.,!?।:;]+", query.casefold()))
    def score(index):
        words = re.findall(r"[^\s.,!?।:;]+", parts[index][1].casefold())
        return len(terms.intersection(words))
    ranked = sorted(range(len(parts)), key=score, reverse=True)
    if not query.strip() and len(parts)>limit:
        ranked = [round(i*(len(parts)-1)/(limit-1)) for i in range(limit)]
    return "\n\n".join(f"[S{i+1}, section/page {parts[i][0]}] {parts[i][1]}" for i in ranked[:limit])

def word_export(title, body):
    doc = Document()
    doc.add_heading(title,0)
    for line in body.splitlines():
        if line.startswith("#"):
            doc.add_heading(line.lstrip("# "),2)
        else:
            doc.add_paragraph(line.replace("**",""))
    buf = BytesIO()
    doc.save(buf)
    return buf.getvalue()

def pdf_export(title, body):
    buf = BytesIO()
    styles = getSampleStyleSheet()
    story = [Paragraph(escape(title), styles["Title"])]
    for line in body.splitlines():
        style = "Heading2" if line.startswith("#") else "BodyText"
        story.append(Paragraph(escape(line.lstrip("# ").replace("**","")),styles[style]))
    SimpleDocTemplate(buf).build(story)
    return buf.getvalue()


