"""
UIU Exam Routine PDF Downloader
================================
Fetches your exam routine from https://examcon.uiu.ac.bd
and saves it as a PDF in the same folder as this script.

USAGE:
  1. Fill in your STUDENT_ID and UCAM_PASSWORD below.
  2. Run:  python uiu_exam_routine.py
  3. Find the PDF in the same folder.
"""

import os
import sys
import requests
from bs4 import BeautifulSoup
from datetime import datetime

# ──────────────────────────────────────────────
STUDENT_ID    = "id"          # your student ID / UCAM username
UCAM_PASSWORD = "pass"  # your UCAM password
# ──────────────────────────────────────────────

BASE_URL   = "https://examcon.uiu.ac.bd"
OUTPUT_DIR = os.path.dirname(os.path.abspath(__file__))   



def fetch_routine(student_id: str, password: str) -> list[dict]:
    """POST credentials to the site and parse the exam table."""
    session = requests.Session()
    session.headers.update({
        "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
                      "AppleWebKit/537.36 (KHTML, like Gecko) "
                      "Chrome/124.0.0.0 Safari/537.36"
    })

    try:
        page = session.get(BASE_URL, timeout=15)
        page.raise_for_status()
    except requests.RequestException as e:
        print(f"[ERROR] Cannot reach {BASE_URL}: {e}")
        sys.exit(1)

    soup = BeautifulSoup(page.text, "html.parser")

    csrf_token = None
    token_field = soup.find("input", {"name": "_token"}) or \
                  soup.find("input", {"name": "csrf_token"}) or \
                  soup.find("input", {"name": "token"})
    if token_field:
        csrf_token = token_field.get("value", "")

    payload = {
        "std_id":   student_id,
        "password": password,
    }
    if csrf_token is not None:
        payload["_token"] = csrf_token


    endpoints = [BASE_URL + "/", BASE_URL]
    response  = None
    for ep in endpoints:
        try:
            r = session.post(ep, data=payload, timeout=20)
            if r.status_code == 200 and "<table" in r.text.lower():
                response = r
                break
        except requests.RequestException:
            continue

    if response is None:
        print("[ERROR] Could not get a valid response from the server.\n"
              "        Check your credentials or try again later.")
        sys.exit(1)

    return _parse_table(response.text, student_id)


def _parse_table(html: str, student_id: str) -> list[dict]:
    """Extract exam rows from the HTML response."""
    soup = BeautifulSoup(html, "html.parser")

    alert = soup.find(class_=lambda c: c and ("alert" in c or "error" in c))
    if alert:
        txt = alert.get_text(strip=True)
        if txt:
            print(f"[SITE MESSAGE] {txt}")

    tables = soup.find_all("table")
    if not tables:
        print("[ERROR] No table found in the response. "
              "Login may have failed — check your credentials.")
        sys.exit(1)

    rows = []
    for table in tables:
        headers = [th.get_text(strip=True) for th in table.find_all("th")]
        if not headers:
            # try first tr as header
            first_tr = table.find("tr")
            if first_tr:
                headers = [td.get_text(strip=True) for td in first_tr.find_all(["td", "th"])]

        for tr in table.find_all("tr")[1:]:
            cells = [td.get_text(" ", strip=True) for td in tr.find_all("td")]
            if not cells:
                continue
            if headers and len(headers) == len(cells):
                rows.append(dict(zip(headers, cells)))
            else:
                rows.append({f"Col{i+1}": v for i, v in enumerate(cells)})

    if not rows:
        print("[WARNING] Table found but no data rows extracted.")
    return rows



def build_pdf(rows: list[dict], student_id: str, output_dir: str) -> str:
    """Render rows into a nicely formatted PDF and return the file path."""
    from reportlab.lib.pagesizes import A4, landscape
    from reportlab.lib import colors
    from reportlab.lib.units import cm
    from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
    from reportlab.platypus import (SimpleDocTemplate, Table, TableStyle,
                                    Paragraph, Spacer)

    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    filename  = os.path.join(output_dir, f"exam_routine_{student_id}_{timestamp}.pdf")

    doc = SimpleDocTemplate(
        filename,
        pagesize=landscape(A4),
        leftMargin=1.5*cm, rightMargin=1.5*cm,
        topMargin=1.5*cm,  bottomMargin=1.5*cm,
    )

    styles = getSampleStyleSheet()
    title_style = ParagraphStyle("title", parent=styles["Title"],
                                 fontSize=16, spaceAfter=4)
    sub_style   = ParagraphStyle("sub",   parent=styles["Normal"],
                                 fontSize=10, spaceAfter=8, textColor=colors.grey)
    cell_style  = ParagraphStyle("cell",  parent=styles["Normal"], fontSize=8, leading=11)

    story = [
        Paragraph("UIU Exam Routine", title_style),
        Paragraph(f"Student ID: {student_id}   |   "
                  f"Generated: {datetime.now().strftime('%d %b %Y, %I:%M %p')}",
                  sub_style),
        Spacer(1, 0.3*cm),
    ]

    if not rows:
        story.append(Paragraph("No exam data found.", styles["Normal"]))
    else:
        headers = list(rows[0].keys())

        table_data = [[Paragraph(f"<b>{h}</b>", cell_style) for h in headers]]

        for row in rows:
            table_data.append([
                Paragraph(str(row.get(h, "")), cell_style) for h in headers
            ])

        page_w = landscape(A4)[0] - 3*cm  # usable width
        col_w  = page_w / len(headers)
        col_widths = [col_w] * len(headers)

        tbl = Table(table_data, colWidths=col_widths, repeatRows=1)
        tbl.setStyle(TableStyle([
            ("BACKGROUND",  (0, 0), (-1, 0),  colors.HexColor("#2e7d32")),
            ("TEXTCOLOR",   (0, 0), (-1, 0),  colors.white),
            ("FONTNAME",    (0, 0), (-1, 0),  "Helvetica-Bold"),
            ("FONTSIZE",    (0, 0), (-1, 0),  9),
            ("ALIGN",       (0, 0), (-1, 0),  "CENTER"),
            ("BOTTOMPADDING", (0, 0), (-1, 0), 6),
            ("TOPPADDING",    (0, 0), (-1, 0), 6),
            ("FONTNAME",    (0, 1), (-1, -1), "Helvetica"),
            ("FONTSIZE",    (0, 1), (-1, -1), 8),
            ("ROWBACKGROUNDS", (0, 1), (-1, -1),
             [colors.white, colors.HexColor("#f1f8e9")]),
            ("VALIGN",      (0, 0), (-1, -1), "MIDDLE"),
            ("TOPPADDING",  (0, 1), (-1, -1), 5),
            ("BOTTOMPADDING", (0, 1), (-1, -1), 5),
            ("GRID",        (0, 0), (-1, -1), 0.5, colors.HexColor("#bdbdbd")),
            ("BOX",         (0, 0), (-1, -1), 1,   colors.HexColor("#2e7d32")),
        ]))
        story.append(tbl)

    doc.build(story)
    return filename



def main():
    print(f"[*] Fetching exam routine for student: {STUDENT_ID}")
    rows = fetch_routine(STUDENT_ID, UCAM_PASSWORD)
    print(f"[*] Extracted {len(rows)} exam row(s).")

    pdf_path = build_pdf(rows, STUDENT_ID, OUTPUT_DIR)
    print(f"[✓] PDF saved → {pdf_path}")


if __name__ == "__main__":
    main()