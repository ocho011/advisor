from typing import Optional
from pathlib import Path


class ReportExporter:
    def export_to_pdf(self, markdown_content: str, output_path: str) -> bool:
        try:
            from reportlab.lib.pagesizes import A4
            from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer
            from reportlab.lib.styles import getSampleStyleSheet
            from reportlab.lib.units import inch

            doc = SimpleDocTemplate(
                output_path,
                pagesize=A4,
                rightMargin=72,
                leftMargin=72,
                topMargin=72,
                bottomMargin=18,
            )

            styles = getSampleStyleSheet()
            story = []

            lines = markdown_content.split("\n")
            for line in lines:
                if line.startswith("# "):
                    story.append(Paragraph(line[2:], styles["Heading1"]))
                elif line.startswith("## "):
                    story.append(Paragraph(line[3:], styles["Heading2"]))
                elif line.startswith("### "):
                    story.append(Paragraph(line[4:], styles["Heading3"]))
                elif line.strip():
                    story.append(Paragraph(line, styles["BodyText"]))
                else:
                    story.append(Spacer(1, 0.1 * inch))

            doc.build(story)
            return True

        except Exception as e:
            print(f"PDF export error: {e}")
            return False

    def export_to_docx(self, markdown_content: str, output_path: str) -> bool:
        try:
            from docx import Document
            from docx.shared import Pt, Inches

            doc = Document()

            lines = markdown_content.split("\n")
            for line in lines:
                if line.startswith("# "):
                    p = doc.add_heading(line[2:], level=1)
                elif line.startswith("## "):
                    p = doc.add_heading(line[3:], level=2)
                elif line.startswith("### "):
                    p = doc.add_heading(line[4:], level=3)
                elif line.strip().startswith("|") and line.strip().endswith("|"):
                    continue
                elif line.strip().startswith("---"):
                    continue
                elif line.strip():
                    p = doc.add_paragraph(line)
                else:
                    doc.add_paragraph()

            doc.save(output_path)
            return True

        except Exception as e:
            print(f"DOCX export error: {e}")
            return False
