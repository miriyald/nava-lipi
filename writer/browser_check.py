from pathlib import Path
from playwright.sync_api import sync_playwright

root = Path(__file__).resolve().parents[1]
with sync_playwright() as p:
    browser = p.chromium.launch(executable_path='/usr/bin/chromium')
    page = browser.new_page(viewport={'width':940,'height':920})
    page.on('console', lambda msg: print(msg.text[:160]))
    def serve(route):
        path = route.request.url.removeprefix('https://writer.test/')
        assert path in ('writer/index.html','writer/NavaLipiWriter-Regular.ttf','writer/TiroTelugu-Regular.ttf','rts.js')
        route.fulfill(path=root/path)
    page.route('https://writer.test/**',serve)
    page.goto('https://writer.test/writer/index.html')
    page.evaluate('document.fonts.ready')
    page.screenshot(path='/tmp/writer.png')
    page.evaluate("()=>Object.defineProperty(navigator,'clipboard',{value:{writeText:async t=>window.saved=t}})")
    for i in range(7):
        page.select_option('#sample',index=i)
        assert page.text_content('#preview')==page.input_value('#source')
        for key in ['unicode','preview']:
            page.click(f'[data-copy="{key}"]')
            assert page.evaluate('window.saved')==page.text_content('#'+key)
    for word in 'amma telugu namaskAraM SrI strI kRshNa rAmuDu an^ka a_i martvul dAridyraMbun grOli'.split():
        page.fill('#source',word)
        widths=page.evaluate("""()=>['preview','unicode'].map(id=>{
          const ctx=document.createElement('canvas').getContext('2d');
          ctx.font='48px '+(id==='preview'?'Writer':'Tiro');
          return ctx.measureText(document.getElementById(id).textContent).width;
        })""")
        print(word,widths)
        assert abs(widths[0]-widths[1])<0.1
    page.set_viewport_size({'width':360,'height':760})
    page.select_option('#sample',index=2)
    assert page.evaluate('document.documentElement.scrollWidth <= innerWidth')
    page.click('#clear')
    assert not page.text_content('#preview') and not page.text_content('#unicode')
    browser.close()
