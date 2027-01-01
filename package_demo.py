"""Embed the three faces once and reuse each URL for the offline download."""
from pathlib import Path
import base64
import html

page = Path("reader.html").read_text()
for script in ["rts.js", "learn.js"]:
    page = page.replace(f'<script src="{script}"></script>', '<script>\n'+Path(script).read_text()+'</script>')
for font in sorted(Path(".").glob("NavaLipi*-Italic.ttf")):
    data = base64.b64encode(font.read_bytes()).decode()
    page = page.replace(f"url({font.name})", f"url(data:font/ttf;base64,{data})")
page = page.replace("el('download').href=file;", """const face = Array.from(document.styleSheets[0].cssRules).find(
    rule=>rule.type===CSSRule.FONT_FACE_RULE && rule.style.fontFamily===name);
  el('download').href=face.style.src.match(/data:[^")]+/)[0];""")
page = page.replace('id="license">', 'id="license">'+html.escape(Path("OFL.txt").read_text()))
Path("Try-Nava-Lipi.html").write_text(page)
