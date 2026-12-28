"""
Convert NearNow_SE_Presentation.pptx directly into an exact 16:9 vector PDF
by reading every slide's shapes, text, tables, and embedded images into HTML/CSS
and printing via headless Chrome. Also renders PNG previews of every slide
for visual QA verification!
"""
import html
import os
import pathlib
import subprocess
import base64
from pptx import Presentation
from pptx.enum.shapes import MSO_SHAPE_TYPE, MSO_SHAPE
from pptx.enum.text import PP_ALIGN, MSO_ANCHOR
from pptx.dml.color import MSO_COLOR_TYPE
import fitz  # pymupdf

BASE = pathlib.Path(r"C:\Users\Rahul\.gemini\antigravity\scratch\nearnow\presentation")
PPTX = BASE / "NearNow_SE_Presentation.pptx"
HTML_OUT = BASE / "_slides_export.html"
PDF_OUT = BASE / "NearNow_SE_Presentation.pdf"
PREVIEW_DIR = BASE / "_previews"
PREVIEW_DIR.mkdir(parents=True, exist_ok=True)
CHROME = r"C:\Program Files\Google\Chrome\Application\chrome.exe"
PROFILE = os.path.join(os.environ.get("TEMP", r"C:\Temp"), "chrome_pdf_prof")
pathlib.Path(PROFILE).mkdir(parents=True, exist_ok=True)

DPI_SCALE = 1.0  # Use inches directly!
EMU_PER_IN = 914400.0


def emu_to_in(v):
    return (v or 0) / EMU_PER_IN


def rgb_hex(color_obj):
    try:
        if color_obj is None or color_obj.type is None:
            return None
        if color_obj.type == MSO_COLOR_TYPE.RGB:
            return f"#{color_obj.rgb}"
    except Exception:
        return None
    return None


def align_css(a):
    if a == PP_ALIGN.CENTER:
        return "center"
    if a == PP_ALIGN.RIGHT:
        return "right"
    if a == PP_ALIGN.JUSTIFY:
        return "justify"
    return "left"


def valign_css(va):
    if va == MSO_ANCHOR.MIDDLE:
        return "center"
    if va == MSO_ANCHOR.BOTTOM:
        return "flex-end"
    return "flex-start"


def render_text_frame(tf, extra_pad=""):
    if tf is None:
        return ""
    va = valign_css(tf.vertical_anchor)
    ml = emu_to_in(tf.margin_left or 0)
    mr = emu_to_in(tf.margin_right or 0)
    mt = emu_to_in(tf.margin_top or 0)
    mb = emu_to_in(tf.margin_bottom or 0)
    paras_html = []
    for p in tf.paragraphs:
        pa = align_css(p.alignment)
        sa = (p.space_after.pt if p.space_after else 0)
        ls = p.line_spacing if isinstance(p.line_spacing, (int, float)) else 1.15
        runs_html = []
        for r in p.runs:
            txt = html.escape(r.text).replace("\n", "<br>")
            if not txt:
                continue
            fn = r.font.name or "Segoe UI"
            fs = r.font.size.pt if r.font.size else 12
            fw = "700" if r.font.bold else "400"
            fi = "italic" if r.font.italic else "normal"
            col = rgb_hex(r.font.color) or "#0F172A"
            runs_html.append(
                f'<span style="font-family:\'{fn}\',Arial,sans-serif;font-size:{fs:.2f}pt;'
                f'font-weight:{fw};font-style:{fi};color:{col};">{txt}</span>'
            )
        inner = "".join(runs_html) or "&nbsp;"
        paras_html.append(
            f'<div style="text-align:{pa};margin-bottom:{sa:.1f}pt;line-height:{ls:.2f};width:100%;">{inner}</div>'
        )
    return (
        f'<div style="width:100%;height:100%;display:flex;flex-direction:column;justify-content:{va};'
        f'padding:{mt:.3f}in {mr:.3f}in {mb:.3f}in {ml:.3f}in;overflow:hidden;box-sizing:border-box;{extra_pad}">'
        + "".join(paras_html)
        + "</div>"
    )


def render_table(tbl_shape):
    tbl = tbl_shape.table
    x, y, w, h = emu_to_in(tbl_shape.left), emu_to_in(tbl_shape.top), emu_to_in(tbl_shape.width), emu_to_in(tbl_shape.height)
    col_ws = [emu_to_in(c.width) for c in tbl.columns]
    cols_tag = "<colgroup>" + "".join(f'<col style="width:{cw:.3f}in;">' for cw in col_ws) + "</colgroup>"
    trs = []
    for ri, row in enumerate(tbl.rows):
        rh = emu_to_in(row.height)
        tds = []
        for ci, cell in enumerate(row.cells):
            bg = "transparent"
            try:
                if cell.fill.type == 1:
                    bg = rgb_hex(cell.fill.fore_color) or "transparent"
            except Exception:
                pass
            tf_html = render_text_frame(cell.text_frame)
            tds.append(
                f'<td style="background:{bg};border:0.6pt solid #CBD5E1;padding:0;vertical-align:middle;height:{rh:.3f}in;">{tf_html}</td>'
            )
        trs.append("<tr>" + "".join(tds) + "</tr>")
    return (
        f'<div style="position:absolute;left:{x:.4f}in;top:{y:.4f}in;width:{w:.4f}in;height:{h:.4f}in;overflow:hidden;">'
        f'<table style="width:100%;height:100%;border-collapse:collapse;table-layout:fixed;">{cols_tag}{"".join(trs)}</table></div>'
    )


def build_html():
    prs = Presentation(str(PPTX))
    sw = emu_to_in(prs.slide_width)
    sh = emu_to_in(prs.slide_height)

    slides_html = []
    for s_idx, slide in enumerate(prs.slides, 1):
        bg_hex = "#FFFFFF"
        try:
            if slide.background.fill.type == 1:
                bg_hex = rgb_hex(slide.background.fill.fore_color) or "#FFFFFF"
        except Exception:
            pass
        elems = []
        for shp in slide.shapes:
            x, y, w, h = emu_to_in(shp.left), emu_to_in(shp.top), emu_to_in(shp.width), emu_to_in(shp.height)
            if shp.has_table:
                elems.append(render_table(shp))
            elif shp.shape_type == MSO_SHAPE_TYPE.PICTURE:
                blob = shp.image.blob
                ext = shp.image.ext or "png"
                b64 = base64.b64encode(blob).decode("ascii")
                mime = "image/jpeg" if ext.lower() in ("jpg", "jpeg") else f"image/{ext.lower()}"
                elems.append(
                    f'<img src="data:{mime};base64,{b64}" '
                    f'style="position:absolute;left:{x:.4f}in;top:{y:.4f}in;width:{w:.4f}in;height:{h:.4f}in;object-fit:fill;" />'
                )
            elif shp.shape_type == MSO_SHAPE_TYPE.TEXT_BOX:
                elems.append(
                    f'<div style="position:absolute;left:{x:.4f}in;top:{y:.4f}in;width:{w:.4f}in;height:{h:.4f}in;">'
                    f'{render_text_frame(shp.text_frame)}</div>'
                )
            else:
                # Auto shape (rect / rounded rect)
                fill_css = "transparent"
                try:
                    if shp.fill.type == 1:
                        fill_css = rgb_hex(shp.fill.fore_color) or "transparent"
                except Exception:
                    pass
                border_css = "none"
                try:
                    if shp.line.fill.type == 1:
                        lc = rgb_hex(shp.line.color)
                        lw = (shp.line.width.pt if shp.line.width else 0.75)
                        if lc:
                            border_css = f"{lw:.2f}pt solid {lc}"
                except Exception:
                    pass
                rad_css = "0"
                try:
                    if shp.auto_shape_type == MSO_SHAPE.ROUNDED_RECTANGLE:
                        adj = float(shp.adjustments[0]) if len(shp.adjustments) else 0.06
                        min_dim = min(w, h)
                        rad_css = f"{max(0.04, min_dim * adj):.3f}in"
                except Exception:
                    pass
                inner = render_text_frame(shp.text_frame) if shp.has_text_frame and shp.text_frame.text.strip() else ""
                elems.append(
                    f'<div style="position:absolute;left:{x:.4f}in;top:{y:.4f}in;width:{w:.4f}in;height:{h:.4f}in;'
                    f'background:{fill_css};border:{border_css};border-radius:{rad_css};box-sizing:border-box;">{inner}</div>'
                )
        slides_html.append(
            f'<section class="slide" style="width:{sw:.3f}in;height:{sh:.3f}in;background:{bg_hex};">'
            + "".join(elems)
            + "</section>"
        )

    doc = f"""<!DOCTYPE html>
<html>
<head>
<meta charset="utf-8">
<style>
  @page {{ size: {sw:.3f}in {sh:.3f}in; margin: 0; }}
  * {{ margin: 0; padding: 0; box-sizing: border-box; -webkit-print-color-adjust: exact !important; print-color-adjust: exact !important; }}
  html, body {{ margin: 0; padding: 0; background: #000; }}
  .slide {{ position: relative; overflow: hidden; page-break-after: always; break-after: page; }}
  .slide:last-child {{ page-break-after: auto; break-after: auto; }}
</style>
</head>
<body>
{"".join(slides_html)}
</body>
</html>"""
    HTML_OUT.write_text(doc, encoding="utf-8")
    print(f"Wrote HTML mirror: {HTML_OUT} ({HTML_OUT.stat().st_size:,} bytes, {len(slides_html)} slides)")


def print_pdf():
    cmd = [
        CHROME,
        "--headless=new",
        "--no-sandbox",
        "--disable-gpu",
        f"--user-data-dir={PROFILE}",
        "--no-pdf-header-footer",
        f"--print-to-pdf={PDF_OUT}",
        HTML_OUT.as_uri(),
    ]
    res = subprocess.run(cmd, capture_output=True, text=True, timeout=60)
    print(f"PDF export exit={res.returncode} size={PDF_OUT.stat().st_size:,} bytes")


def render_previews():
    doc = fitz.open(str(PDF_OUT))
    print(f"PDF page count: {len(doc)}")
    # Clear old previews
    for old in PREVIEW_DIR.glob("*.png"):
        old.unlink()
    for i, page in enumerate(doc, 1):
        pix = page.get_pixmap(dpi=100)
        pix.save(str(PREVIEW_DIR / f"slide_{i:02d}.png"))
    doc.close()
    # Create 2 contact sheets (slides 1-13 and 14-25) for rapid visual inspection!
    from PIL import Image, ImageDraw
    def make_sheet(start, end, out_name):
        cols = 4
        imgs = [PREVIEW_DIR / f"slide_{i:02d}.png" for i in range(start, end + 1)]
        sample = Image.open(imgs[0])
        tw, th = 420, int(420 * sample.height / sample.width)
        rows = (len(imgs) + cols - 1) // cols
        pad = 14
        canvas = Image.new("RGB", (cols * tw + (cols + 1) * pad, rows * th + (rows + 1) * pad), (30, 41, 59))
        for idx, p in enumerate(imgs):
            im = Image.open(p).resize((tw, th), Image.Resampling.LANCZOS)
            r, c = divmod(idx, cols)
            canvas.paste(im, (pad + c * (tw + pad), pad + r * (th + pad)))
        outp = BASE / out_name
        canvas.save(outp)
        print(f"Saved contact sheet: {outp}")
    make_sheet(1, 13, "_qa_sheet_1.png")
    make_sheet(14, 25, "_qa_sheet_2.png")


if __name__ == "__main__":
    build_html()
    print_pdf()
    render_previews()
