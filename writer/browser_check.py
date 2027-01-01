from pathlib import Path
from playwright.sync_api import sync_playwright

root = Path(__file__).resolve().parents[1]
with sync_playwright() as p:
    browser = p.chromium.launch(executable_path='/usr/bin/chromium')
    page = browser.new_page(viewport={'width':940,'height':920})
    page.on('console', lambda msg: print(msg.text[:160]))
    def serve(route):
        path = route.request.url.removeprefix('https://writer.test/')
        assert path in ('writer/index.html','writer/mixed.js','writer/NavaLipiWriter-Regular.ttf','writer/TiroTelugu-Regular.ttf','rts.js')
        route.fulfill(path=root/path)
    page.route('https://writer.test/**',serve)
    page.goto('https://writer.test/writer/index.html')
    page.evaluate('document.fonts.ready')
    page.screenshot(path='/tmp/writer.png')
    page.evaluate("()=>Object.defineProperty(navigator,'clipboard',{value:{writeText:async t=>window.saved=t}})")
    for i in range(10):
        page.select_option('#sample',index=i)
        if i!=8:
            assert page.text_content('#ready')==page.input_value('#source')
        else:
            assert '`hello@example.org' in page.text_content('#ready')
            assert 'https://example.org/path_a?id=2&lang=te' in page.text_content('#unicode')
        for key in ['unicode','preview']:
            page.click(f'[data-copy="{key}"]')
            assert page.evaluate('window.saved')==page.text_content('#ready' if key=='preview' else '#unicode')
    for word in 'amma telugu namaskAraM SrI strI kRshNa rAmuDu an^ka a_i martvul dAridyraMbun grOli'.split():
        page.fill('#source',word)
        widths=page.evaluate("""()=>['preview','unicode'].map(id=>{
          const ctx=document.createElement('canvas').getContext('2d');
          ctx.font='48px '+(id==='preview'?'Writer':'Tiro');
          return ctx.measureText(document.getElementById(id).textContent).width;
        })""")
        print(word,widths)
        assert abs(widths[0]-widths[1])<0.1
    page.fill('#source','amma New York telugu')
    page.locator('#source').evaluate('e=>e.setSelectionRange(5,13)')
    page.click('#keep')
    assert page.text_content('#unicode')=='అమ్మ New York తెలుగు'
    page.fill('#source','shree namaskaaram')
    page.check('#easy')
    assert page.text_content('#unicode')=='శ్రీ నమస్కారం'
    assert page.text_content('#preview')=='SrI namaskaaraM'
    page.uncheck('#easy')
    page.select_option('#sample',index=7)
    page.screenshot(path='/tmp/writer03.png',full_page=True)
    page.set_viewport_size({'width':360,'height':760})
    page.select_option('#sample',index=8)
    link = page.locator('#preview .literal').last
    assert link.text_content() == 'https://example.org/path_a?id=2&lang=te'
    assert link.evaluate("e=>e.getClientRects().length>1 && getComputedStyle(e).fontFamily.startsWith('Tiro')")
    page.screenshot(path='/tmp/links03.png',full_page=True)
    assert page.evaluate('document.documentElement.scrollWidth <= innerWidth')
    page.click('#clear')
    assert not page.text_content('#preview') and not page.text_content('#unicode')
    browser.close()
