"""Optional Chrome/Chromium tests for the standalone repair demonstration."""
import os,shutil
from pathlib import Path
from playwright.sync_api import sync_playwright

with sync_playwright() as pw:
    browser=pw.chromium.launch(executable_path=shutil.which('google-chrome') or shutil.which('chromium'),
                               headless=True)
    page=browser.new_page(viewport={'width':1190,'height':980})
    errors=[]
    page.on('pageerror',lambda e:errors.append(str(e)))
    page.goto(Path('repair.html').resolve().as_uri())
    assert not errors,errors
    assert '1,002' in page.inner_text('#title')
    assert '1 wrong' in page.inner_text('#label').lower()
    if os.getenv('SHOTS'):page.screenshot(path=os.environ['SHOTS']+'/repair.png',full_page=True)
    print(page.evaluate("""()=>{
      let count=0;
      for(let i=0;i<D.coords.length;i++)for(let k=0;k<2;k++){
        let [x,y]=seed(i,k);
        for(let j=0;j<13;j++)[x,y]=[y,18n*y-x];
        let q=fromTerms(String(x),String(y));
        if(!q||q.i!==i||q.n!==13||q.side!==k)throw Error('failed terms at '+i);
        count++;
      }
      return count+' shifted starts matched.'
    }"""))
    page.click('[data-kind=two]')
    assert page.inner_text('#title')=='No safe correction'
    page.click('[data-kind=three]')
    assert '1,002' in page.inner_text('#title')
    page.select_option('#mode','p16')
    page.click('[data-kind=one]')
    assert '1,002' in page.inner_text('#title')
    page.select_option('#mode','base')
    assert 'Wrong match' in page.inner_text('#title')
    page.click('#readTab')
    page.select_option('#mode','p18')
    page.fill('#observed','10110110010100010?')
    assert '1,002' in page.inner_text('#title')
    page.fill('#observed','----')
    assert 'Check' in page.inner_text('#title')
    page.click('#demoTab')
    page.click('#terms summary')
    page.click('#identify')
    assert 'index 0' in page.inner_text('#termStatus')
    page.fill('#x','11')
    page.click('#identify')
    assert 'No catalogue' in page.inner_text('#termStatus')
    page.click('#terms summary')
    page.click('[data-kind=mix]')
    for w in [320,391,480,760,910,1200]:
        page.set_viewport_size({'width':w,'height':810})
        if w==391 and os.getenv('SHOTS'):page.screenshot(path=os.environ['SHOTS']+'/phone.png',full_page=True)
        assert page.evaluate('document.documentElement.scrollWidth <= innerWidth'),w
    assert not errors,errors
    print('Demo, entry, rejection, wrong-match warning and six viewport checks passed.')
    browser.close()
