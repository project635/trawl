#!/usr/bin/env python3
"""Build .txt + styled .pdf from the Trawl markdown docs.
PDF style: black body (#111), dark code blocks (#1a1d27 / white),
navy table headers. Uses wkhtmltopdf."""
import subprocess, pathlib, markdown

DOCS = ["README.md", "docs/adapter-notes.md", "wordlists/RECIPE.md"]

CSS = """
@page { margin: 18mm 16mm; }
body { font-family: -apple-system,"Segoe UI",Helvetica,Arial,sans-serif;
       color:#111; font-size:11.5pt; line-height:1.5; }
h1 { color:#0b1f3a; border-bottom:3px solid #0b1f3a; padding-bottom:6px; }
h2 { color:#0b1f3a; border-bottom:1px solid #c3ccd8; padding-bottom:3px; margin-top:22px; }
h3 { color:#1a2a44; }
a { color:#1a4f8a; text-decoration:none; }
code { font-family:"SF Mono",Consolas,"Liberation Mono",monospace; font-size:10pt;
       background:#eef1f5; color:#111; padding:1px 4px; border-radius:3px; }
pre { background:#1a1d27; color:#ffffff; padding:12px 14px; border-radius:6px;
      overflow:auto; line-height:1.4; }
pre code { background:transparent; color:#ffffff; padding:0; }
table { border-collapse:collapse; width:100%; margin:14px 0; font-size:10.5pt; }
th { background:#0b1f3a; color:#ffffff; text-align:left; padding:7px 9px; border:1px solid #0b1f3a; }
td { padding:6px 9px; border:1px solid #c3ccd8; vertical-align:top; color:#111; }
tr:nth-child(even) td { background:#f4f6f9; }
blockquote { border-left:4px solid #b11; background:#fff4f4; margin:14px 0;
             padding:8px 14px; color:#111; border-radius:0 4px 4px 0; }
strong { color:#0b1f3a; }
"""

HTML = ("<!doctype html><html><head><meta charset='utf-8'>"
        "<style>{css}</style></head><body>{body}</body></html>")

for doc in DOCS:
    src = pathlib.Path(doc)
    md_text = src.read_text(encoding="utf-8")

    # .txt = plain-text copy of the source (LF endings)
    src.with_suffix(".txt").write_text(md_text, encoding="utf-8", newline="\n")

    # .md -> html -> pdf
    body = markdown.markdown(md_text, extensions=["tables", "fenced_code", "toc"])
    html = HTML.format(css=CSS, body=body)
    html_path = src.with_suffix(".html")
    html_path.write_text(html, encoding="utf-8", newline="\n")
    pdf_path = src.with_suffix(".pdf")
    subprocess.run(
        ["wkhtmltopdf", "--enable-local-file-access", "--quiet",
         str(html_path), str(pdf_path)],
        check=True,
    )
    html_path.unlink()  # drop the intermediate
    print(f"[trawl] {doc} -> .txt + .pdf")

print("[trawl] docs built.")
