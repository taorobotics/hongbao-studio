from pathlib import Path
import os,sys,json,tempfile
from PIL import Image
from playwright.sync_api import sync_playwright, expect

folder=Path(tempfile.mkdtemp(prefix='hongbao-ui-'))

project=Path(__file__).resolve().parent.parent
if len(sys.argv)>1: project=Path(sys.argv[1]).resolve()
sizes=[(320,568),(360,640),(375,667),(390,844),(412,915),(430,932),(568,320),(640,360),(667,375),(740,800),(741,500),(768,1024),(844,390),(1024,768),(1280,720),(1366,768),(1920,1080)]
def check(browser,name):
    out=folder/name;out.mkdir(exist_ok=True)
    page=browser.new_page(offline=name=="chrome",has_touch=True,reduced_motion="reduce", viewport={'width':390,'height':844})
    page.route('https://**',lambda route:route.abort())
    page.route('http://**',lambda route:route.abort())
    errors=[]
    page.on('pageerror',lambda error:errors.append(str(error)))
    page.on('request',lambda request:errors.append(request.url) if request.url.startswith('http') else None)
    page.set_default_timeout(15000)
    page.goto((project/'index.html').as_uri(),wait_until='networkidle')
    cards=page.locator('.work');cards.nth(2).wait_for()
    for w,h in sizes:
        print(name, w, h)
        page.set_viewport_size(dict(width=w,height=h))
        page.mouse.move(0,0)
        page.evaluate('window.scrollTo(0,0)')
        assert page.evaluate('document.documentElement.scrollWidth<=innerWidth'),(name,w)
        if w in [390,1366]:page.screenshot(path=out/f'home-{w}.png')
        cards.first.evaluate('b => b.scrollIntoView({block:"center",behavior:"instant"})')
        page.evaluate('()=>new Promise(done=>requestAnimationFrame(()=>requestAnimationFrame(done)))')
        cards.first.tap()
        expect(page.locator('#edit')).to_be_visible()
        metrics=page.evaluate("""()=>{
          const rect=s=>document.querySelector(s).getBoundingClientRect()
          const visible=s=>{
            const b=rect(s),d=rect("#edit")
            return b.width>0&&b.height>0&&b.top>=d.top-.5&&b.bottom<=d.bottom+.5&&b.left>=d.left-.5&&b.right<=d.right+.5
          }
          const bad=['#preview','#cover','#card','#editTitle','#edit .close','#replace','#reset','#editorModes button:first-child','#editorModes button:last-child','#wish','#status','#saveRecipe'].filter(s=>!visible(s))
          const overlap=(a,b)=>{const x=rect(a),y=rect(b);return x.left<y.right&&x.right>y.left&&x.top<y.bottom&&x.bottom>y.top}
          const pairs=[['#preview','#editorModes'],['#edit .close','#editorModes'],['#editTitle','#replace'],['#wish','#count'],['#cover','#card'],['#preview','.delivery'],['.controls','.delivery']]
          const cut=[...document.querySelectorAll('#edit,.sliders,.heading,.delivery,.desk,.controls')].filter(e=>e.scrollWidth>e.clientWidth+1).map(el=>el.className||el.id)
          return {bad,collision:pairs.filter(p=>overlap(...p)),cut}
        }""")
        if any(metrics.values()) or w in [320,390,568,640,844,768,1366]:page.screenshot(path=out/f'editor-{w}.png')
        if any(metrics.values()):errors.append([w,h,metrics])
        for label in ['顶部留白','缩放','左右取景','上下取景']:
            assert page.get_by_role('slider',name=label,exact=True).count()==1,(name,label)
        page.locator('#edit .heading .close').tap()
        expect(page.locator('#edit')).to_be_hidden()
    print(name,browser.version,'layout',len(sizes),errors,folder)
    page.locator('#modes [data-view=motion]').tap()
    expect(page.locator('#gallery')).to_be_hidden()
    clips=page.locator('.clip')
    expect(clips).to_have_count(3)
    expect(page.locator('.playback[data-playing=true]')).to_have_count(0)
    for w,h in sizes:
        page.set_viewport_size(dict(width=w,height=h))
        assert page.evaluate("""()=>document.documentElement.scrollWidth<=innerWidth &&
            [...document.querySelectorAll('#modes,.toolbar,.clip,.caption,.clipFiles,.clip .title')]
                .every(e=>e.scrollWidth<=e.clientWidth+1)"""),(name,w)
    page.set_viewport_size(dict(width=390,height=844))
    media=project/'skills/hongbao-studio/assets/motion'
    for i,scene in enumerate(['gilt','moon','persimmon']):
        clip=clips.nth(i)
        player=clip.locator('.playback')
        player.tap()
        expect(player).to_have_attribute("data-playing","true",timeout=8000)
        if clip.locator('video').is_visible():
            page.wait_for_function('i=>document.querySelectorAll("video")[i].currentTime>0',arg=i)
        else:
            assert clip.locator('img').evaluate("async e=>{await e.decode();return e.naturalWidth===270}")
        player.tap()
        expect(player).to_have_attribute("data-playing","false")
        for button,suffix in [('.apply','.mp4'),('.getGif','-preview.gif')]:
            with page.expect_download() as d:clip.locator(button).tap()
            assert d.value.suggested_filename==scene+suffix
            path=d.value.path()
            assert path.read_bytes()==(media/(scene+suffix)).read_bytes()
            if suffix.endswith('gif'):
                with Image.open(path) as gif:
                    assert gif.size==(270,360) and gif.n_frames==30 and gif.info['loop']==0
                    assert sum(gif.seek(k) or gif.info['duration'] for k in range(30))==3000
    page.locator('#modes [data-view=open]').tap()
    assert page.evaluate("()=>[...document.querySelectorAll('video')].every(v=>v.paused)")
    print(name,'motion',len(sizes),'viewports, playback and 6 matching files')
    page.set_viewport_size(dict(width=390,height=844))
    test_r=dict(v=1,template='gilt',art='custom',wish='月圆人亦圆',space=18,zoom=153,x=25,y=76)
    def request_img():
        page.locator('#recipeFile').set_input_files(dict(name="my.json",mimeType='application/json',buffer=json.dumps(test_r).encode()))
        page.locator('#attach').wait_for()
        expect(page.locator('#cover')).to_be_hidden()
        expect(page.locator('#saveRecipe')).to_be_hidden()
        expect(page.locator('#attachSummary')).to_contain_text('月圆人亦圆')
    page.locator('#modes [data-view=motion]').tap()
    request_img()
    page.locator('#attach .close').tap()
    cards.first.tap()
    assert page.locator('#wish').input_value()=='瑞气盈门'
    page.keyboard.press('Escape')
    request_img()
    page.locator('#artFile').dispatch_event('cancel')
    expect(page.locator('#attachNote')).to_contain_text('保留配方')
    page.locator('#artFile').set_input_files(dict(name="oops.png",mimeType='image/png',buffer=b'wrong file'))
    expect(page.locator('#attachNote')).to_contain_text('不能读取')
    page.screenshot(path=out/'retry.png')
    with page.expect_file_chooser() as f:page.locator('#attachFile').tap()
    f.value.set_files(project/'examples/moon-cover.jpg')
    page.locator('#wish').wait_for()
    expect(page.locator('#status')).to_contain_text('自选画稿')
    for k in ['space','zoom','wish','x','y']:assert page.locator('#'+k).input_value()==str(test_r[k]),k
    with page.expect_download() as d:page.locator('#saveRecipe').tap()
    assert json.loads(d.value.path().read_text('utf8'))==test_r
    page.locator('#wish').fill('一二三四五六七八九十十一十二十三')
    page.locator('#editorModes [data-view="card"]').tap()
    page.locator('#zoom').press('ArrowRight')
    expect(page.locator('#wishError')).to_be_in_viewport()
    expect(page.locator('#card')).to_be_disabled()
    expect(page.locator('#saveRecipe')).to_be_disabled()
    page.screenshot(path=out/'warning.png')
    page.locator('#wish').fill('福满家门')
    expect(page.locator('#wishError')).to_be_empty()
    expect(page.locator('#card')).to_be_enabled()
    page.locator('#reset').tap()
    assert page.locator('#wish').input_value()=='瑞气盈门'
    page.keyboard.press('Escape')
    for i in range(3):
        cards.nth(i).tap()
        for scene in ['card','bubble','art','open']:
            page.locator(f'#editorModes [data-view={scene}]').tap()
            assert page.locator('#editorModes [aria-pressed=true]').count()==1
        for kind in ['card','cover']:
            with page.expect_download() as d:page.locator('#'+kind).tap()
            path=d.value.path()
            assert Image.open(path).size==(957,1278)
            if kind=='cover':
                print(name,'cover',i,path.stat().st_size)
                assert path.stat().st_size<=500000
        page.keyboard.press('Escape')
    for selector in ['#showSkill','#showHelp']:
        page.locator(selector).tap()
        expect(page.locator('dialog[open]')).to_be_visible()
        page.keyboard.press('Escape')
        expect(page.locator('dialog[open]')).to_have_count(0)
    print(name,'results',errors)
    page.close()
    return errors

with sync_playwright() as p:
    all_errors=[]
    for name in os.getenv('BROWSERS','chrome webkit').split():
        b=p.chromium.launch(channel="chrome") if name=='chrome' else p.webkit.launch()
        try:all_errors.extend(check(b,name))
        finally:b.close()
    assert not all_errors,all_errors

