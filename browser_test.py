from playwright.sync_api import sync_playwright
from pathlib import Path
with sync_playwright() as p:
 b=p.chromium.launch(executable_path='/usr/bin/chromium',args=['--no-sandbox'])
 page=b.new_page(viewport={'width':960,'height':780})
 page.on('console',lambda msg:print(msg.text[:100]))
 page.set_content(Path("Try-Nava-Lipi.html").read_text())
 page.evaluate("document.fonts.ready")
 page.screenshot(path='/tmp/page.png')
 for i in range(4):
  page.select_option('#sample',index=i)
  txt=page.locator('#source').input_value()
  assert txt==page.locator('#output').text_content()
  print(txt)
 for s,r in [('తెలుగు','telugu'),('కై','kai'),('అమ్మ','amma'),('శ్రీ','SrI'),('కృష్ణ','kRshNa')]:
  widths=page.evaluate("""pair=>{let c=document.createElement('canvas').getContext('2d');c.font='italic 38px Reader';return pair.map(t=>c.measureText(t).width)}""",[s,r])
  print(s,widths)
  assert abs(widths[0]-widths[1])<0.1
 b.close()
