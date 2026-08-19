"""Render the project docs to print-ready PDFs.

Pipeline: markdown -> styled HTML -> Edge/Chrome headless --print-to-pdf.
No pandoc or LaTeX needed. Run from the repo root:  python _gen_pdf.py
"""

import datetime
import os
import re
import shutil
import subprocess
import sys
import tempfile

import markdown

ROOT = os.path.dirname(os.path.abspath(__file__))

DOCS = [
    ("02-product/prd.md", "02-product/prd.pdf"),
    ("03-hardware/hardware_doc/hardware-spec.md", "03-hardware/hardware_doc/hardware-spec.pdf"),
    ("03-hardware/hardware_doc/pin-config.md", "03-hardware/hardware_doc/pin-config.pdf"),
]

BROWSERS = [
    r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe",
    r"C:\Program Files\Microsoft\Edge\Application\msedge.exe",
    r"C:\Program Files\Google\Chrome\Application\chrome.exe",
    r"C:\Program Files (x86)\Google\Chrome\Application\chrome.exe",
]

# CJK-capable stacks; the mono stack needs box-drawing and geometric glyphs for
# the ASCII block diagrams, hence the CJK font as a fallback.
CSS = """
@page { size: A4; margin: 16mm 14mm 16mm 14mm; }
* { box-sizing: border-box; }
body {
  font-family: "Segoe UI", "Microsoft JhengHei", "Microsoft YaHei", sans-serif;
  font-size: 10.5pt; line-height: 1.55; color: #16202b; margin: 0;
  -webkit-print-color-adjust: exact; print-color-adjust: exact;
}
h1 {
  font-size: 21pt; margin: 0 0 2mm; color: #0f172a; letter-spacing: -.2pt;
  border-bottom: 2.5px solid #0f172a; padding-bottom: 3mm;
}
h2 {
  font-size: 14pt; margin: 9mm 0 3mm; color: #0f172a;
  border-bottom: 1px solid #cbd5e1; padding-bottom: 1.5mm;
  break-after: avoid; break-inside: avoid;
}
h3 { font-size: 11.5pt; margin: 6mm 0 2mm; color: #1e3a5f; break-after: avoid; }
h4 { font-size: 10.5pt; margin: 4mm 0 1.5mm; break-after: avoid; }
p, li { orphans: 2; widows: 2; }
p { margin: 0 0 2.6mm; }
ul, ol { margin: 0 0 3mm; padding-left: 6.5mm; }
li { margin: 0 0 1.2mm; }
li > ul, li > ol { margin-top: 1.2mm; }
strong { color: #0b1220; }
hr { border: none; border-top: 1px solid #e2e8f0; margin: 7mm 0; }

.provenance {
  font-size: 8.5pt; color: #64748b; margin: 0 0 6mm;
  display: flex; gap: 4mm; flex-wrap: wrap;
}
.provenance code { background: none; border: none; padding: 0; color: #64748b; }

table {
  border-collapse: collapse; width: 100%; margin: 0 0 4mm;
  font-size: 8.8pt; table-layout: auto;
}
thead { display: table-header-group; }
tr { break-inside: avoid; }
th, td {
  border: 1px solid #d4dbe4; padding: 1.6mm 2.2mm;
  text-align: left; vertical-align: top;
  /* break-word, not anywhere: `anywhere` feeds a 1-character min-content width
     into auto table layout, which squeezes narrow columns like GPIO into
     one letter per line. break-word only splits a word that cannot fit alone. */
  word-break: normal; overflow-wrap: break-word; hyphens: none;
}
th { background: #0f172a; color: #fff; font-weight: 600; }
tbody tr:nth-child(even) td { background: #f7f9fb; }

code {
  font-family: Consolas, "Cascadia Mono", "DejaVu Sans Mono", "Microsoft JhengHei", monospace;
  font-size: 9pt; background: #eef2f6; border: 1px solid #dee5ec;
  border-radius: 2px; padding: 0 1.1mm;
}
pre {
  background: #f7f9fb; border: 1px solid #dee5ec; border-left: 3px solid #94a3b8;
  border-radius: 3px; padding: 3mm 3.5mm; margin: 0 0 4mm;
  break-inside: avoid; white-space: pre-wrap;
}
pre code {
  background: none; border: none; padding: 0; font-size: 8.6pt; line-height: 1.42;
  font-family: Consolas, "Cascadia Mono", "DejaVu Sans Mono", "Microsoft JhengHei", monospace;
}
/* ASCII art with CJK mixed in only lines up when latin and CJK advances are
   exactly 1:2, which needs one dual-width family rather than Consolas + a
   fallback. Applied per-block so pure-ASCII code keeps Consolas. */
pre.cjk-art code {
  font-family: NSimSun, "MS Gothic", SimSun, "Microsoft JhengHei", monospace;
  font-size: 9pt;
}
blockquote {
  margin: 0 0 4mm; padding: 2mm 4mm; border-left: 3px solid #94a3b8;
  background: #f7f9fb; color: #33415a;
}
a { color: #16202b; text-decoration: none; }
a[href^="http"] { color: #1d4ed8; text-decoration: underline; }
.filelink { color: #334155; border-bottom: 1px dotted #94a3b8; }
img { max-width: 100%; }
"""

REL_LINK = re.compile(r'<a href="(?!https?:|#|mailto:)([^"]+)">(.*?)</a>', re.S)
CODE_BLOCK = re.compile(r"<pre>(<code[^>]*>)(.*?)</code></pre>", re.S)
CJK = re.compile(r"[\u3000-\u303f\u3400-\u4dbf\u4e00-\u9fff\uff00-\uffef]")


def tag_cjk_block(m):
    open_tag, body = m.group(1), m.group(2)
    cls = ' class="cjk-art"' if CJK.search(body) else ""
    return f"<pre{cls}>{open_tag}{body}</code></pre>"


def build_html(md_path, md_text):
    html = markdown.markdown(
        md_text,
        extensions=["tables", "fenced_code", "sane_lists", "attr_list", "md_in_html"],
    )

    # Relative links point at repo files and would be dead clicks in a PDF.
    # Keep the label, drop the href, mark it so it still reads as a file reference.
    html = REL_LINK.sub(lambda m: f'<span class="filelink">{m.group(2)}</span>', html)

    html = CODE_BLOCK.sub(tag_cjk_block, html)

    stamp = datetime.date.today().isoformat()
    rel = md_path.replace("\\", "/")
    provenance = (
        f'<div class="provenance"><span>Source: <code>{rel}</code></span>'
        f"<span>Rendered {stamp}</span>"
        f"<span>Cross-references point to files in the repository</span></div>"
    )
    # Slot the provenance line in right after the document title.
    if "</h1>" in html:
        html = html.replace("</h1>", "</h1>" + provenance, 1)
    else:
        html = provenance + html

    title = os.path.basename(md_path)
    return (
        f'<!DOCTYPE html><html lang="en"><head><meta charset="utf-8">'
        f"<title>{title}</title><style>{CSS}</style></head><body>{html}</body></html>"
    )


def find_browser():
    for path in BROWSERS:
        if os.path.exists(path):
            return path
    for name in ("msedge", "chrome"):
        found = shutil.which(name)
        if found:
            return found
    return None


def page_count(pdf_path):
    with open(pdf_path, "rb") as fh:
        blob = fh.read()
    n = blob.count(b"/Type /Page") - blob.count(b"/Type /Pages")
    return n if n > 0 else len(re.findall(rb"/Type\s*/Page[^s]", blob))


def main():
    browser = find_browser()
    if not browser:
        sys.exit("No Edge or Chrome found — cannot print to PDF.")
    print("browser:", browser)

    tmp = tempfile.mkdtemp(prefix="docpdf_")
    failed = False

    for src, dst in DOCS:
        src_abs = os.path.join(ROOT, src)
        dst_abs = os.path.join(ROOT, dst)
        if not os.path.exists(src_abs):
            print("MISSING", src)
            failed = True
            continue

        with open(src_abs, encoding="utf-8") as fh:
            md_text = fh.read()

        html_path = os.path.join(tmp, os.path.basename(src) + ".html")
        with open(html_path, "w", encoding="utf-8") as fh:
            fh.write(build_html(src, md_text))

        if os.path.exists(dst_abs):
            os.remove(dst_abs)

        subprocess.run(
            [
                browser, "--headless", "--disable-gpu", "--no-pdf-header-footer",
                f"--print-to-pdf={dst_abs}", "file:///" + html_path.replace("\\", "/"),
            ],
            capture_output=True, timeout=120,
        )

        if os.path.exists(dst_abs):
            kb = os.path.getsize(dst_abs) / 1024
            print(f"OK   {dst}  {kb:.0f} KB, {page_count(dst_abs)} pages")
        else:
            print("FAIL", dst)
            failed = True

    print("\nintermediate HTML kept in", tmp)
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
