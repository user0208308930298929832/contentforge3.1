
import io, csv
from datetime import datetime
from typing import Dict, Any
from fpdf import FPDF

def _safe(text:str)->str:
    return text.encode('latin-1', 'replace').decode('latin-1')

def export_csv_bytes(contents: Dict[str, Any]) -> bytes:
    output = io.StringIO()
    w = csv.writer(output)
    w.writerow(["type","platform","idea","caption","hashtags","cta"])
    for s in contents.get("shorts", []):
        w.writerow(["short", s.get("platform",""), s.get("idea",""), s.get("caption",""),
                    " ".join(s.get("hashtags", [])), s.get("cta","")])
    for c in contents.get("carousels", []):
        w.writerow(["carousel","instagram", c.get("title",""),
                    " | ".join(c.get("bullets", [])), "", ""])
    for b in contents.get("blogs", []):
        w.writerow(["blog","blog", b.get("title",""),
                    " | ".join(b.get("outline", [])), "", ""])
    return output.getvalue().encode("utf-8")

def export_txt_bytes(contents: Dict[str, Any]) -> bytes:
    lines = [f"# Export {datetime.utcnow().isoformat()}Z", ""]
    lines.append("## Shorts")
    for s in contents.get("shorts", []):
        lines += [f"### {s.get('platform','').upper()} — {s.get('idea','')}", s.get("caption","")]
        if s.get("hashtags"): lines.append(" ".join(s["hashtags"]))
        if s.get("cta"): lines.append(f"CTA: {s['cta']}")
        lines.append("")
    lines.append("## Carrosséis (IG)")
    for c in contents.get("carousels", []):
        lines.append(f"### {c.get('title','')}")
        for b in c.get("bullets", []): lines.append(f"- {b}")
        lines.append("")
    lines.append("## Blogs")
    for b in contents.get("blogs", []):
        lines.append(f"### {b.get('title','')}")
        for o in b.get("outline", []): lines.append(f"- {o}")
        lines.append("")
    return "\n".join(lines).encode("utf-8")

def export_pdf_bytes(contents: Dict[str, Any], title: str="ContentForge Report") -> bytes:
    pdf = FPDF()
    pdf.set_auto_page_break(auto=True, margin=12)
    pdf.add_page()
    pdf.set_font("Helvetica", "B", 16)
    pdf.cell(0, 10, _safe(title), ln=1)
    pdf.set_font("Helvetica", size=11)

    def section(h):
        pdf.set_font("Helvetica","B",13); pdf.ln(2); pdf.cell(0,8,_safe(h),ln=1); pdf.set_font("Helvetica", size=11)

    section("Shorts")
    for s in contents.get("shorts", []):
        pdf.multi_cell(0,6, _safe(f"- [{s.get('platform','').upper()}] {s.get('idea','')}"))
        pdf.multi_cell(0,6, _safe(f"  {s.get('caption','')}"))
        if s.get("hashtags"): pdf.multi_cell(0,6, _safe("  " + " ".join(s["hashtags"])))
        if s.get("cta"): pdf.multi_cell(0,6, _safe(f"  CTA: {s['cta']}"))
        pdf.ln(1)

    section("Carrosséis (IG)")
    for c in contents.get("carousels", []):
        pdf.multi_cell(0,6, _safe(f"- {c.get('title','')}"))
        for b in c.get("bullets", []): pdf.multi_cell(0,6, _safe(f"   • {b}"))
        pdf.ln(1)

    section("Blogs")
    for b in contents.get("blogs", []):
        pdf.multi_cell(0,6, _safe(f"- {b.get('title','')}"))
        for o in b.get("outline", []): pdf.multi_cell(0,6, _safe(f"   • {o}"))
        pdf.ln(1)

    return bytes(pdf.output(dest="S").encode("latin-1"))
