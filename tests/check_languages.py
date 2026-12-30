"""Check all UI languages on a local build or on the published website."""
from pathlib import Path
from playwright.sync_api import sync_playwright, expect
import sys

url = sys.argv[1] if len(sys.argv)>1 else (Path(__file__).resolve().parents[1]/"index.html").as_uri()
sizes = [(320,568),(360,650),(390,844),(568,320),(741,510),(768,1024),(850,630),(1080,800),(1440,980)]
failures=[]
with sync_playwright() as pw:
    browser=pw.chromium.launch(channel="chrome")
    for locale in ["zh-CN","zh-Hant","en","ja"]:
        page=browser.new_page(reduced_motion="reduce")
        page.on("pageerror", lambda error:failures.append(str(error)))
        page.set_default_timeout(10000)
        page.goto(url+"?lang="+locale,wait_until="domcontentloaded",timeout=80000)
        page.locator(".work").last.wait_for()
        expect(page.locator('html')).to_have_attribute("lang",locale)
        assert page.locator('#language').input_value()==locale
        print(locale,page.locator("h1").inner_text(),flush=True)
        for name,selector in [('home',None),('edit','.work'),('generate','#generate'),('install','#showSkill'),('motion','#modes [data-view=motion]')]:
            if selector:
                page.locator(selector).first.click()
            if name=='edit':
                expect(page.locator('#wishError')).to_be_empty()
            if name=='install':
                expect(page.locator('#installation')).to_contain_text('--list')
            if name=='generate':
                assert page.locator("#idea").input_value()
            for w,h in sizes:
                page.set_viewport_size(dict(width=w,height=h))
                bad=page.evaluate("""()=>{
                  const css='header,.toolbar,.service-links,#modes,.caption,.clipFiles,.intro,dialog[open],.heading,.controls,.delivery,#editorModes,#artForm,.actions,.languages'
                  const cut=[...document.querySelectorAll(css)].filter(e=>e.clientWidth&&e.scrollWidth>e.clientWidth+2).map(e=>e.id||e.className||e.tagName)
                  if(document.documentElement.scrollWidth>innerWidth+1)cut.push('document')
                  const rect=s=>document.querySelector(s).getBoundingClientRect()
                  if(rect('.brand').right>rect('nav').left+1)cut.push('header collision')
                  if(rect('#edit').width&&rect('.heading h2').right>rect('#replace').left)cut.push('title collision')
                  if(rect('#edit').width&&rect('.delivery').bottom>rect('#edit').bottom+1)cut.push('delivery')
                  return cut
                }""")
                if bad:failures.append([locale,name,w,bad])
                if (bad or w in (390,1440)) and (Path('output')).is_dir():
                    page.screenshot(path=f'output/{locale}-{name}-{w}.png')
            if name in ['edit','generate','install']:
                page.keyboard.press('Escape')
        page.close()
    browser.close()
    assert not failures,failures
