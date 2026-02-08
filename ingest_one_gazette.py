import pdfplumber
import sqlite3
import re
from pathlib import Path

# ---- CONFIG ----
PDF_PATH = Path("gazettes/SA_Gazette_1857_01.pdf")
DB_PATH = "gazettes.db"

# ---- METADATA PARSING ----
def parse_metadata(pdf_path):
    """
    Expected filename: SA_Gazette_YYYY_ISSUE.pdf
    """
    match = re.search(r"(\d{4})_(\d+)", pdf_path.stem)
    if not match:
        raise ValueError("Filename must contain year and issue")

    year = int(match.group(1))
    issue = int(match.group(2))
    gazette_id = f"SA_{year}_{issue:03d}"

    return gazette_id, year, issue

gazette_id, year, issue = parse_metadata(PDF_PATH)

# ---- DB CONNECTION ----
conn = sqlite3.connect(DB_PATH)
cur = conn.cursor()

# ---- PDF PROCESSING ----
with pdfplumber.open(PDF_PATH) as pdf:
    for page_number, page in enumerate(pdf.pages, start=1):
        text = page.extract_text()

        if not text or not text.strip():
            continue  # skip blank pages

        cur.execute("""
            INSERT INTO pages (
                gazette_id,
                year,
                issue,
                page,
                text,
                source_pdf
            )
            VALUES (?, ?, ?, ?, ?, ?)
        """, (
            gazette_id,
            year,
            issue,
            page_number,
            text,
            PDF_PATH.name
        ))

        print(f"Inserted page {page_number}")

conn.commit()
conn.close()

print("Done.")