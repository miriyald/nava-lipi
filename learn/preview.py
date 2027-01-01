from pathlib import Path
from base64 import b64encode
from html import escape
import sys

root = Path(__file__).resolve().parent
page = '''<!doctype html>
<html lang="en"><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Nava Lipi Learn · Proof 03</title>
<style>
@font-face{font-family:Learn;src:url(data:font/ttf;base64,FONTDATA)}
*{box-sizing:border-box}
body{max-width:920px;padding:4vh 5vw;margin:auto;background:#faf6ed;color:#153f37;font:16px/1.5 system-ui}
header,.row{display:flex;justify-content:space-between;align-items:center;flex-wrap:wrap;gap:10px}
header{border-bottom:1px solid #ccc5b5;padding-bottom:16px}
b,label,small{font:bold 12px system-ui;letter-spacing:.1em;text-transform:uppercase}
small,summary{color:#973b1c}
h1{font:normal clamp(32px,5vw,50px) Georgia,serif;letter-spacing:-.03em;margin:24px 0 0}
p{margin:10px 0 20px}
textarea,button,select{font:inherit;color:inherit;border:1px solid #bfb9a9;background:#fffefa;border-radius:8px;padding:8px}
textarea{width:100%;font-size:22px;line-height:1.65;padding:14px;margin:10px 0 18px}
section{background:#103e38;color:#fffaeb;border-radius:14px;padding:20px}
section b{color:#ffcf88}input{vertical-align:middle;accent-color:#ffcf88}
#proof{font:38px/3.1 Learn;white-space:pre-wrap;overflow-wrap:anywhere;min-height:2.8em}
footer,details{font-size:14px}pre{white-space:pre-wrap}summary,button,select{cursor:pointer}
a{color:#963a1a;text-underline-offset:3px}
nav,.downloads{display:flex;align-items:center;gap:14px;flex-wrap:wrap}
.downloads{margin:18px 0;font-size:15px}
.downloads a:first-child{background:#973b1c;color:white;text-decoration:none;padding:10px 15px;border-radius:8px}
</style>
<header><b>Nava Lipi Learn</b><small>Proof 03 · Classic RTS</small></header>
<h1>One word, two scripts</h1>
<p>Paste Telugu or choose a sample. Each hint belongs to the Telugu unit below it. Copying the preview keeps the original text.</p>
<div class="row"><label for="source">Telugu text</label>
<div><select id="sample" aria-label="Sample"><option>At home</option><option>Vowels</option><option>Vowel signs</option><option>Joined letters · క్ష్మీ</option><option>Two lines</option><option>Consonant pairs</option><option>Longer clusters</option><option>Vemana</option><option disabled value="">Samples</option></select>
<button id="clear">Clear</button></div></div>
<textarea id="source" lang="te" rows="2" spellcheck="false"></textarea>
<section><div class="row"><b>Learn font</b><label>Size <input id="size" type="range" min="22" max="64" value="38"> <span id="px">38 px</span></label></div>
<div id="proof" lang="te"></div></section>
<footer><p>This proof covers all 1,225 consonant pairs in the RTS table and 68 selected longer clusters. Some combinations will appear without hints. The readings follow the written units, so అమ్మ shows <em>a</em> and <em>mma</em>.</p>
Created by Dileep Miriyala · Development assistance by Astra
<details><summary>Font credits and licenses</summary><pre>LICENSES</pre></details></footer>
<script>
const samples=['లక్ష్మీ నాకు కథ చెప్పింది.', 'అ ఆ ఇ ఈ ఉ ఊ ఋ ఎ ఏ ఐ ఒ ఓ ఔ', 'క కా కి కీ కు కూ కృ కె కే కై కొ కో కౌ క్', 'క్ష క్ష్మ క్ష్మి క్ష్మీ లక్ష్మీ శ్రీలక్ష్మీ స్త్రీ విద్యార్థి', 'నమస్కారం. నా పేరు సీత.\\nనాకు తెలుగు పుస్తకం ఇష్టం.', 'భక్తి జ్ఞానం శక్తి శ్రద్ధ పుష్పం విద్య పక్షి మిత్రుడు అక్షరం', 'క్ష్మీ లక్ష్మీ స్త్రీ రాష్ట్రం తత్త్వం స్వాతంత్ర్యం', 'గంగిగోవు పాలు గరిటడైనను చాలు\\nవిశ్వదాభిరామ వినుర వేమ'];
const el=id=>document.getElementById(id);
function render(){el('proof').textContent=el('source').value}
el('sample').onchange=()=>{el('source').value=samples[el('sample').selectedIndex];render()};
el('source').oninput=()=>{el('sample').value='';render()};
el('clear').onclick=()=>{el('source').value='';el('source').oninput();el('source').focus()};
el('size').oninput=()=>{el('proof').style.fontSize=el('size').value+'px';el('px').textContent=el('size').value+' px'};
el('sample').onchange();
document.fonts.load('38px Learn').catch(()=>el('proof').textContent='Unable to load the Learn font.');
</script></html>'''
licenses = '\n'.join((root.parent/path).read_text() for path in ['OFL.txt','writer/OFL.txt'])
data = b64encode((root/'NavaLipiLearn-POC.ttf').read_bytes()).decode()
(root/'Try-Learn.html').write_text(page.replace('LICENSES',escape(licenses)).replace('FONTDATA',data))

if '--site' in sys.argv:
    target = root.parent/'site'/'learn'
    target.mkdir(parents=True,exist_ok=True)
    web = page.replace('LICENSES',escape(licenses)).replace('data:font/ttf;base64,FONTDATA','NavaLipiLearn-POC.ttf')
    web = web.replace('</header>', '''<nav><a href="../">Reader</a><a href="../writer/">Writer</a><a href="../blog/">Story</a><a href="../paper/">Paper</a></nav></header>''')
    web = web.replace('<footer>', '''<div class="downloads">
<a href="NavaLipiLearn-POC.ttf" download>Download Learn font</a>
<a href="Learn-Sample.pdf">View PDF</a><a href="Learn-Sample.docx">Word sample</a>
<a href="Try-Learn.html" download>Offline reader</a><a href="NavaLipiLearn.zip">Full kit</a></div>
<footer><p>Install the font and select <strong>Nava Lipi Learn POC</strong> for Telugu text. Start at 20–24 pt with automatic line spacing. Microsoft Word compatibility is still being tested.</p>''')
    (target/'index.html').write_text(web)
