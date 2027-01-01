"""Check the offline reader in Chromium, including the actual downloaded bytes."""
from pathlib import Path
from playwright.sync_api import sync_playwright

with sync_playwright() as p:
    browser = p.chromium.launch(executable_path='/usr/bin/chromium')
    page = browser.new_page(viewport={'width':960,'height':920})
    errors = []
    page.on('pageerror', lambda e: errors.append(str(e)))
    page.set_content(Path("Try-Nava-Lipi.html").read_text())
    page.evaluate("document.fonts.ready")
    for index in range(4):
        page.select_option('#sample', index=index)
        assert page.locator('#source').input_value() == page.locator('#output').text_content()
    page.locator('#source').fill('రాముడు సీత ఇష్టం మంచి')
    for name, expected in [('Classic','rAmuDu sIta ishTaM maMchi'),
                           ('Easy','raamuḍu seeta ishṭam manchi'),
                           ('Phonetic','rāmuḍu sīta iṣṭaṁ maṁci')]:
        page.locator('button').filter(has_text=name).click()
        assert page.locator('.word').first.evaluate("e=>getComputedStyle(e,'::before').fontFamily") == name
        widths = page.evaluate("""([name,expected])=>{
          const c=document.createElement('canvas').getContext('2d');
          c.font='italic 38px '+name;
          return [document.querySelector('#output').textContent,expected].map(t=>c.measureText(t).width)
        }""",[name,expected])
        print(name, widths)
        assert abs(widths[0]-widths[1]) < 0.1
        with page.expect_download(timeout=4000) as result:
            page.click('#download')
        filename = 'NavaLipi'+('' if name=='Classic' else name)+'-Italic.ttf'
        assert result.value.suggested_filename == filename
        assert result.value.path().read_bytes() == Path(filename).read_bytes()
    source = page.locator('#source')
    page.click('#clear')
    assert page.is_checked('#rts')
    assert source.get_attribute('lang') == 'en'
    assert 'amma' in page.inner_text('#typing')
    page.keyboard.type('amma telugu namaskAraM SrI manchi rAmuDu')
    assert source.input_value() == 'అమ్మ తెలుగు నమస్కారం శ్రీ మంచి రాముడు', source.input_value()
    page.keyboard.press('Backspace')
    assert source.input_value().endswith('డ్')
    page.keyboard.type('u')
    assert page.locator("#output").evaluate("e=>{const s=getSelection();s.selectAllChildren(e);return s.toString()}") == source.input_value()
    page.check('#practice')
    word = page.locator('.word').first
    assert word.evaluate("e=>getComputedStyle(e,'::before').visibility") == 'hidden'
    word.click()
    assert word.evaluate("e=>getComputedStyle(e,'::before').visibility") == 'visible'
    page.click('#read')
    assert page.locator('.word').count() == 0
    page.click('#learn')
    page.uncheck('#practice')
    page.click('#clear')
    page.uncheck('#rts')
    page.keyboard.type('English ')
    page.keyboard.insert_text('తెలుగు')
    assert source.input_value() == 'English తెలుగు'
    page.check('#rts')
    page.evaluate("""Object.defineProperty(navigator,'clipboard',{value:{
      readText:async()=> 'amma తెలుగు'
    },configurable:true})""")
    source.evaluate('e=>e.select()')
    page.click('#paste')
    assert source.input_value() == 'amma తెలుగు'
    page.locator('summary').first.click()
    source.evaluate('e=>e.setSelectionRange(0,4)')
    page.click('#convert')
    assert source.input_value() == 'అమ్మ తెలుగు'
    page.click('#clear')
    page.click('#undo')
    assert source.input_value() == 'అమ్మ తెలుగు'
    page.evaluate("()=>{navigator.clipboard.readText=async()=>{throw Error('blocked')}}")
    page.click('#paste')
    assert 'Ctrl+V' in page.inner_text('#message')
    page.locator('summary').first.click()
    page.select_option('#sample','0')
    page.screenshot(path='/tmp/nava-learn.png',full_page=True)
    page.set_viewport_size({'width':375,'height':900})
    assert page.evaluate('document.documentElement.scrollWidth <= innerWidth')
    page.screenshot(path='/tmp/nava-mobile.png',full_page=True)
    assert not errors, errors
    browser.close()
