from pathlib import Path
import base64
import html

font = Path("NavaLipi-Italic.ttf")
data = base64.b64encode(font.read_bytes()).decode()
page = Path("reader.html").read_text().replace(font.name, "data:font/ttf;base64,"+data)
page = page.replace('id="license">', 'id="license">'+html.escape(Path("OFL.txt").read_text()))
Path("Try-Nava-Lipi.html").write_text(page)
