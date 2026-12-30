'use strict'
const $ = id => document.getElementById(id)
const W=957, H=1278
const {templates,recipe,custom,locales}=JSON.parse($('state').textContent)
const langCode=new URLSearchParams(location.search).get('lang')||'zh-CN'
const preferred=({'zh-TW':'zh-Hant','zh-HK':'zh-Hant',jp:'ja'})[langCode]||langCode
const locale=Object.hasOwn(locales,preferred)?preferred:'zh-CN'
const textMap=locales[locale]
const regionalFont=locale==='ja'?'Noto Sans JP':locale==='zh-Hant'?'Noto Sans TC':'Noto Sans SC'
function tr(value){
  if(!textMap||!value)return value
  // Leave spaces that separate dynamic parts of a label in the source string.
  const key=value.trimEnd().trimStart()
  if(!Object.hasOwn(textMap,key))return value
  return value.replace(key,()=>textMap[key])
}
function localize(root){
  if(!textMap)return
  const walker=document.createTreeWalker(root,NodeFilter.SHOW_TEXT)
  while(walker.nextNode()){
    const node=walker.currentNode
    if(!node.parentElement?.matches('script,style,option[lang]'))node.nodeValue=tr(node.nodeValue)
  }
  for(const el of root.querySelectorAll('[title],[aria-label],[placeholder],[alt],meta[name=description]')){
    for(const attr of ['title','aria-label','placeholder','alt','content']){
      if(el.hasAttribute(attr))el.setAttribute(attr,tr(el.getAttribute(attr)))
    }
  }
}
document.documentElement.lang=locale
localize(document)
localize($('motionTemplate').content)
for(const t of templates){
  for(const key of ['title','medium','alt','wish','motion','tip','style','idea']){
    if(t[key])t[key]=tr(t[key])
  }
}
$('language').value=locale
$('languageName').textContent=$('language').selectedOptions[0].textContent
if(locale!=='zh-CN'){
  for(const link of document.querySelectorAll('.brand a,footer a:first-of-type')){
    const target=new URL(link.href)
    target.searchParams.set('lang',locale)
    link.href=target.href
  }
}
$('language').onchange=()=>{
  const url=new URL(location.href),lang=$('language').value
  const edited=works.some(w=>w.owned||JSON.stringify(w.r)!==JSON.stringify(makeRecipe(w.t)))||$('creator').hasAttribute('data-complete')
  if(edited&&!confirm(tr('更换语言会重新打开网页。请先保存画稿和配方，继续吗？'))){
    $('language').value=locale
    return
  }
  if(lang==='zh-CN')url.searchParams.delete('lang')
  else url.searchParams.set('lang',lang)
  location.assign(url.href)
}
const views={open:tr('拆红包'),bubble:tr('聊天气泡'),art:tr('封面图'),card:tr('贺卡')}
const notes={
  motion:tr('原版动效不套用自选画稿或祝福。微信动态素材请选 MP4，GIF 仅供预览。'),
  open:tr('拆红包为遮挡示意。头像、昵称、祝福和开钮不会写入封面。'),
  bubble:tr('聊天气泡为局部裁切示意。实际范围可在微信后台调整。'),
  art:tr('封面图只含画稿。下载后还需要在微信平台审核、购买和发放。'),
  card:tr('祝福贺卡可以作为图片发给亲友。微信封面请另存纯图。')
}
const sans='Manrope,"'+regionalFont+'","Noto Sans SC","PingFang SC","Microsoft YaHei",sans-serif'
let selected=null, mode='open', editMode='open', pending=null, imageRequest=0
const makeRecipe=t=>({v:1,template:t.id,art:'example',wish:t.wish,zoom:100,x:50,y:50,space:t.space})
const works=templates.map(t=>({t,r:makeRecipe(t)}))
const clips=[]
const reduceMotion=matchMedia('(prefers-reduced-motion: reduce)')
function loadImage(src){
  return new Promise((resolve,reject)=>{
    const im=new Image()
    im.onload=()=>resolve(im)
    im.onerror=()=>reject(new Error(tr('不能读取图片，请换一张 JPG、PNG 或 WebP。')))
    im.src=src
  })
}
function checkRecipe(r){
  const integer=(n,l,h)=>Number.isInteger(n)&&n>=l&&n<=h
  return r&&r.v===1&&Object.keys(r).length===8&&works.some(w=>w.t.id===r.template)
    &&['example','custom'].includes(r.art)&&typeof r.wish==='string'&&r.wish.trim()
    &&![...r.wish].some(c=>c.codePointAt(0)<32||c.codePointAt(0)===127)
    &&[...r.wish].length<=12&&integer(r.zoom,100,180)&&integer(r.x,0,100)
    &&integer(r.y,0,100)&&integer(r.space,0,35)
}
function frame(work){
  const {t,r}=work, img=work.owned||work.art
  const c=document.createElement('canvas')
  c.width=W;c.height=H
  const g=c.getContext('2d',{alpha:false,colorSpace:'srgb'})
  g.imageSmoothingQuality='high'
  const k=Math.max(W/img.width,H/img.height)*r.zoom/100
  const dw=img.width*k,dh=img.height*k,top=H*r.space/100
  g.fillStyle=t.base;g.fillRect(0,0,W,H)
  g.drawImage(img,(W-dw)*r.x/100,top+(H-dh)*r.y/100,dw,dh)
  if(top>0){
    const gradient=g.createLinearGradient(0,0,0,top+H*.18)
    gradient.addColorStop(0,t.base)
    gradient.addColorStop(top/(top+H*.18),t.base)
    gradient.addColorStop(1,t.base+'00')
    g.fillStyle=gradient;g.fillRect(0,0,W,top+H*.18)
  }
  return c
}
function label(g,value,y,color,size,font=sans,width=810,weight=600,x=W/2){
  g.save()
  g.fillStyle=color;g.textAlign='center';g.textBaseline='middle'
  g.font=weight+' '+size+'px '+font
  const px=Math.floor(size*Math.min(1,width/Math.max(1,g.measureText(value).width)))
  g.font=weight+' '+px+'px '+font
  g.fillText(value,x,y,width)
  g.restore()
}
function circle(g,x,y,r,fill){
  g.beginPath();g.arc(x,y,r,0,2*Math.PI);g.fillStyle=fill;g.fill()
}
function show(work,c,view){
  const g=c.getContext('2d'),{r,t}=work
  const raw=frame(work)
  g.save()
  g.clearRect(0,0,W,H)
  if(view==='bubble'){
    g.fillStyle='#ebe7df';g.fillRect(0,0,W,H)
    const w=795,h=345,top=342
    g.beginPath();g.roundRect(81,top,w,590,32);g.clip()
    g.fillStyle='#fff';g.fillRect(0,0,W,H)
    const sy=Math.max(0,Math.min(H-415,(t.bubbleY+r.space)*H/100-208))
    g.drawImage(raw,0,sy,W,415,81,top,w,h)
    g.fillStyle='#da592e';g.fillRect(81,top+h,w,152)
    label(g,r.wish,top+h+75,'#fff7e3',53,sans,690,500)
    label(g,tr('微信红包'),top+h+198,'#726963',34,sans,360,400)
  }else if(view==='open'){
    const bottom=1140
    g.fillStyle='#cb493a';g.fillRect(0,0,W,H)
    g.save()
    g.beginPath();g.moveTo(0,0);g.lineTo(W,0);g.lineTo(W,bottom-100)
    g.quadraticCurveTo(W/2,bottom+94,0,bottom-100);g.closePath();g.clip()
    g.drawImage(raw,0,0)
    g.restore()
    g.save()
    g.shadowColor='#2b10055c';g.shadowBlur=8
    const sender=tr('小满的红包')
    g.font='500 42px '+sans
    const avatar=W/2-27-Math.min(410,g.measureText(sender).width)/2
    circle(g,avatar,266,30,t.ink)
    label(g,tr('春'),266,t.base,38,sans,55,700,avatar)
    label(g,sender,266,t.ink,42,sans,410,500,W/2+42)
    label(g,r.wish,405,t.ink,75,sans,675,680)
    g.restore()
    g.save();g.shadowBlur=10;g.shadowOffsetY=7;g.shadowColor='#5a231945'
    circle(g,W/2,bottom,115,'#efc58b');g.restore()
    circle(g,W/2,bottom,105,'#c99d61');circle(g,W/2,bottom,102,'#f5cf95')
    label(g,tr('開'),bottom,'#543319',97,sans,150,550)
  }else{
    g.drawImage(raw,0,0)
    if(view==='card'){
      g.shadowColor='#3d12074d';g.shadowBlur=6
      label(g,tr('丁  未    ·    二  〇  二  七'),H*.085,t.ink,30,sans,650,530)
      label(g,[...r.wish].length<=5?[...r.wish].join(' '):r.wish,H*.177,t.ink,94,sans,764,760)
    }
  }
  g.restore()
  c.setAttribute('aria-label',work.t.title+' · '+views[view]+(locale==='en'?'. ':'。')+(work.owned?tr('自选画稿'):t.alt))
}
function syncModes(id,current){
  for(const b of $(id).children)b.setAttribute('aria-pressed',String(b.dataset.view===current))
}
function initModes(id,fn){
  const modes={...views}
  if(id==='modes'&&works.some(w=>w.t.movie))modes.motion=tr('动态')
  for(const [key,name] of Object.entries(modes)){
    const b=document.createElement('button')
    b.dataset.view=key;b.textContent=name;b.onclick=()=>fn(key)
    if(key==='motion'){
      b.insertAdjacentHTML('afterbegin','<svg viewBox="0 0 24 24" aria-hidden="true"><path fill-rule="evenodd" d="M12 1a11 11 0 1 0 0 22 11 11 0 0 0 0-22ZM9 6v12l10-6Z"/></svg>')
      b.title=tr('播放动态封面，下载 MP4 或 GIF')
    }
    $(id).append(b)
  }
}
function mediaBlob(src,mime){
  const bytes=Uint8Array.from(atob(src.split(',')[1]),c=>c.charCodeAt(0))
  return new Blob([bytes],{type:mime})
}
function makeClip({t,art}){
  const clip=$('motionTemplate').content.firstElementChild.cloneNode(true)
  const play=clip.querySelector('.playback'), video=clip.querySelector('video'), image=clip.querySelector('img')
  const save=clip.querySelector('.apply'), gif=clip.querySelector('.getGif')
  const poster=frame({t,art,r:makeRecipe(t)}).toDataURL('image/jpeg',.87)
  const movie=mediaBlob(t.movie,'video/mp4')
  const detail=clip.querySelector('.material')
  let fallback=!video.canPlayType('video/mp4; codecs="avc1.640020"')
  let requested=false,timer
  clip.querySelector('.title').textContent=t.title
  detail.textContent=(t.motion||t.medium)+tr(' · 原版')
  image.src=poster;image.hidden=false;video.muted=true
  function status(playing){
    play.dataset.playing=String(playing)
    play.setAttribute('aria-label',(playing?tr('暂停'):tr('播放'))+t.title+tr('动态封面'))
  }
  function useGif(){
    clearTimeout(timer)
    fallback=true
    video.pause()
    video.hidden=true;image.hidden=false
    image.src=requested&&t.gif?t.gif:poster
    if(!t.gif){
      detail.textContent=tr('请下载后播放')
      play.disabled=true
    }
    status(requested&&!!t.gif)
  }
  async function setPlaying(on){
    requested=on
    clearTimeout(timer)
    if(fallback){useGif();return}
    if(!on){video.pause();status(false);return}
    // Some WebKit builds advertise H.264 but never produce a frame.
    timer=setTimeout(()=>{if(requested&&video.readyState<2)useGif()},1800)
    try{
      await video.play()
    }catch(error){
      if(fallback)return
      if(error.name==='NotSupportedError')useGif()
      else if(video.paused){requested=false;status(false)}
    }
  }
  video.onplaying=()=>{
    if(fallback||!requested){video.pause();return}
    clearTimeout(timer);video.classList.add('ready');status(true)
  }
  video.onpause=()=>{if(!fallback)status(false)}
  video.onerror=useGif
  if(!fallback)video.src=URL.createObjectURL(movie)
  status(false)
  play.onclick=()=>setPlaying(play.dataset.playing!=='true')
  for(const [button,src,name,mime] of [[save,t.movie,t.id+'.mp4','video/mp4'],[gif,t.gif,t.id+'-preview.gif','image/gif']]){
    if(!src){button.hidden=true;continue}
    button.setAttribute('aria-label',tr('下载')+t.title+(button===save?tr('动态封面 MP4'):tr('预览 GIF')))
    button.onclick=()=>download(button===save?movie:mediaBlob(src,mime),name)
  }
  $('motionGallery').append(clip)
  return setPlaying
}
reduceMotion.addEventListener('change',()=>{if(reduceMotion.matches)clips.forEach(toggle=>toggle(false))})
function gallery(next){
  mode=next;syncModes('modes',mode)
  $('sceneNote').textContent=notes[next]+tr(' 示例为 AI 画稿。')
  const motion=next==='motion'
  $('gallery').hidden=motion;$('motionGallery').hidden=!motion
  if(motion&&!clips.length){
    for(const w of works)if(w.t.movie)clips.push(makeClip(w))
  }
  for(const toggle of clips)toggle(motion&&!reduceMotion.matches)
  if(!motion)for(const w of works)show(w,w.canvas,mode)
  if(!motion&&location.hash==='#motion')history.replaceState(null,'',location.pathname+location.search)
}
function update(next){
  editMode=next;syncModes('editorModes',next)
  show(selected,$('preview'),next)
  $('count').textContent=[...selected.r.wish].length+' / 12'
  const invalid=!checkRecipe(selected.r)
  $('wish').setAttribute('aria-invalid',String(invalid))
  const warning=invalid?tr('请输入 1 至 12 字的单行祝福语。'):''
  if($('wishError').textContent!==warning)$('wishError').textContent=warning
  $('saveRecipe').disabled=invalid
  $('card').disabled=invalid||$('card').hasAttribute('aria-busy')
  $('zOut').textContent=selected.r.zoom+'%'
  $('sOut').textContent=selected.r.space+'%'
  const img=selected.owned||selected.art
  const scale=Math.max(W/img.width,H/img.height)*selected.r.zoom/100
  $('x').disabled=scale*img.width-W<3
  $('y').disabled=scale*img.height-H<3
  for(const k of ['x','y']){
    $(k+'Out').textContent=$(k).disabled?tr('放大后可调'):selected.r[k]+'%'
  }
  $('status').textContent=(selected.owned?tr('自选画稿'):tr('AI 试样'))+' · 957 × 1278'
  $('editNote').textContent=''
}
function edit(w,next=mode){
  imageRequest++
  pending=null
  selected=w
  $('edit').removeAttribute('data-await')
  $('edit').setAttribute('aria-labelledby','editTitle')
  for(const k of ['space','zoom','x','y','wish'])$(k).value=w.r[k]
  $('editTitle').textContent=w.t.title
  $('tip').textContent=w.owned?tr('自选画稿只在本机处理。配方不会保存图片，请另外保管原画。'):w.t.tip
  update(next)
  if(!$('edit').open)$('edit').showModal()
  $('edit').querySelector('.controls').scrollTop=0
}
function requestArt(w,r){
  selected=w;pending=r
  $('edit').setAttribute('data-await','')
  $('edit').setAttribute('aria-labelledby','attachTitle')
  $('attachSummary').textContent=w.t.title+' · '+r.wish+tr(' · 缩放 ')+r.zoom+'%'
  $('attachNote').textContent=''
  $('edit').showModal()
  $('attachFile').focus()
}
function reset(){
  pending=null
  selected.owned=null;selected.r=makeRecipe(selected.t);edit(selected,editMode)
}
function download(blob,name){
  const url=URL.createObjectURL(blob),link=document.createElement('a')
  link.href=url;link.download=name;document.body.append(link);link.click();link.remove()
  setTimeout(()=>URL.revokeObjectURL(url),45000)
}
function ready(){
  if(pending)return false
  if(checkRecipe(selected.r))return true
  $('wish').focus();return false
}
async function exportImage(card){
  if(pending||(card&&!ready()))return
  const btn=card?$('card'):$('cover'), work=selected
  btn.disabled=true;btn.setAttribute('aria-busy','true')
  const notify=msg=>{if(selected===work&&!pending&&$('edit').open)$('editNote').textContent=msg}
  try{
    const out=frame(work)
    if(card)show(work,out,'card')
    for(const q of [.97,.94,.9,.85,.78,.7,.6,.48,.35]){
      const blob=await new Promise(cb=>out.toBlob(cb,'image/jpeg',q))
      if(!blob||blob.type!=='image/jpeg')throw new Error(tr('当前浏览器未能编码 JPEG，请换用新版浏览器。'))
      if(!card&&blob.size>500000)continue
      download(blob,work.t.id+(card?'-card':'-cover')+'.jpg')
      notify((card?tr('贺卡'):tr('封面'))+tr('已生成，957 × 1278 像素，')+(blob.size/1000).toFixed(1)+(locale==='en'?' KB.':' KB。'))
      return
    }
    throw new Error(tr('封面仍超过 500 KB，请换一张纹理较少的画。'))
  }catch(e){notify(e.message)}
  finally{btn.removeAttribute('aria-busy');btn.disabled=card&&!checkRecipe(selected.r)}
}
$('cover').onclick=()=>exportImage(false)
$('card').onclick=()=>exportImage(true)
$('reset').onclick=reset
$('saveRecipe').onclick=()=>{
  if(!ready())return
  download(new Blob([JSON.stringify(selected.r,null,2)],{type:'application/json'}),selected.t.id+'.json')
  $('editNote').textContent=tr('已生成配方，包含祝福语和取景参数，不包含图片。')
}
for(const k of ['space','zoom','x','y'])$(k).oninput=()=>{
  selected.r[k]=Number($(k).value)
  update(editMode)
}
$('wish').oninput=()=>{
  selected.r.wish=$('wish').value
  update(editMode==='art'?'open':editMode)
}
$('replace').onclick=$('attachFile').onclick=()=>$('artFile').click()
$('artFile').onchange=async e=>{
  const file=e.target.files[0],w=selected, recipeToApply=pending
  e.target.value=''
  if(!file)return
  const request=++imageRequest
  const note=recipeToApply?$('attachNote'):$('editNote')
  note.textContent=tr('正在读取本地画稿…')
  let url
  try{
    if(!['image/png','image/jpeg','image/webp'].includes(file.type)||file.size>15*1024*1024)
      throw new Error(tr('请选择 15 MiB 以内的 JPG、PNG 或 WebP。'))
    url=URL.createObjectURL(file)
    const image=await loadImage(url)
    if(request!==imageRequest||w!==selected||!$('edit').open)return
    w.owned=image
    if(recipeToApply)w.r=recipeToApply
    w.r.art='custom'
    edit(w,recipeToApply?mode:editMode)
    if(recipeToApply)$('replace').focus()
    $('editNote').textContent=tr('画稿已在本机载入。请检查主体位置和文字对比度。')
  }catch(e){if(request===imageRequest)note.textContent=e.message}
  finally{if(url)URL.revokeObjectURL(url)}
}
$('artFile').oncancel=()=>{
  if(pending)$('attachNote').textContent=tr('已保留配方，可重新选择原画。')
  else $('editNote').textContent=tr('已取消选图，保留之前的试样。')
}
$('import').onclick=()=>$('recipeFile').click()
$('recipeFile').onchange=async e=>{
  const file=e.target.files[0]
  e.target.value='';$('error').textContent=''
  if(!file)return
  try{
    if(file.size>4096)throw Error()
    const r=JSON.parse(await file.text())
    if(!checkRecipe(r))throw Error()
    const w=works.find(w=>w.t.id===r.template)
    if(mode==='motion')gallery('open')
    if(r.art==='custom'){
      requestArt(w,r)
    }else{
      w.owned=null;w.r=r;edit(w)
    }
  }catch{$('error').textContent=tr('无法读取这份配方，请选择岁笺导出的 v1 JSON 文件。')}
}
$('edit').onclose=()=>{
  if($('edit').open)return
  imageRequest++;pending=null
  gallery(mode)
}
for(const b of document.querySelectorAll('.close'))b.onclick=()=>b.closest('dialog').close()
for(const d of document.querySelectorAll('dialog'))d.addEventListener('click',e=>{
  if(e.target!==d)return
  const p=d.getBoundingClientRect()
  if(e.clientX<p.left||e.clientX>p.right||e.clientY<p.top||e.clientY>p.bottom)d.close()
})
$('showSkill').onclick=()=>$('skill').showModal()
const packaged=document.body.hasAttribute('data-skill-package')
$('skillPackage').hidden=!packaged
const source=packaged&&/^https?:$/.test(location.protocol)&&!['localhost','127.0.0.1','[::1]'].includes(location.hostname)
  ? tr('从这里下载独立 Skill 包并解压，读取 hongbao-studio/SKILL.md。')+'\n'+$('skillPackage').href
  : tr('请使用当前项目的 skills/hongbao-studio 目录，或解压我附上的 hongbao-studio-skill.zip，读取其中的 hongbao-studio/SKILL.md。')
$('installation').textContent=[
  tr('请为当前 AI 助手安装 hongbao-studio Skill，用于制作羊年红包封面。'),
  'https://github.com/taorobotics/hongbao-studio/tree/main/skills/hongbao-studio',source,
  tr('按当前环境的安装方式保留完整目录和已有修改。安装后在 Skill 目录运行 python -X utf8 scripts/studio.py --list，验证三款模板。用「青山共月」生成离线试样并告诉我结果。若无法完成，请说明原因。')
].join('\n')
function openSkill(){
  if(location.hash==='#skill'&&!document.querySelector('dialog[open]'))$('skill').showModal()
  if(location.hash==='#motion'&&works.some(w=>w.t.movie)&&!document.querySelector('dialog[open]'))gallery('motion')
  if(location.hash==='#generate'&&!document.querySelector('dialog[open]'))$('generate').click()
}
window.addEventListener('hashchange',openSkill)
$('skill').onclose=()=>{
  if(location.hash==='#skill')history.replaceState(null,'',location.pathname+location.search)
}
$('showHelp').onclick=()=>$('help').showModal()
async function copyGuide(el,label){
  try{
    await navigator.clipboard.writeText($(el).textContent)
    $('guideNote').textContent=label+tr('已复制。')
    const b=el==='installation'?$('copyInstall'):$('copy')
    b.textContent=tr('已复制')
    clearTimeout(b.resetLabel)
    b.resetLabel=setTimeout(()=>{b.textContent=tr('复制')+label},1800)
  }catch{
    window.getSelection().selectAllChildren($(el))
    $('guideNote').textContent=tr('已选中')+label+tr('，请手动复制。')
  }
}
$('copyInstall').onclick=()=>copyGuide('installation',tr('安装提示词'))
$('copy').onclick=()=>copyGuide('prompt',tr('试用提示词'))
async function start(){
  await Promise.all([
    ...[450,650,800].flatMap(weight=>[
      document.fonts.load(weight+' 32px "'+regionalFont+'"',tr('羊年红包封面')),
      document.fonts.load(weight+' 18px Manrope','Quizwink')
    ]),
    ...works.map(async w=>{w.art=await loadImage(w.t.src)})
  ])
  for(const w of works){
    const b=document.createElement('button')
    b.className='work'
    b.innerHTML='<canvas width="957" height="1278" role="img"></canvas><span class="caption"><span><span class="title"></span><span class="material"></span></span><span class="apply"><svg viewBox="0 0 24 24" aria-hidden="true"><path d="M14 5l5 5M4 20l5-1L21 7l-4-4L5 15Z"/></svg>套用</span></span>'
    localize(b)
    b.querySelector('.title').textContent=w.t.title
    b.querySelector('.material').textContent=w.t.medium
    w.canvas=b.querySelector('canvas')
    b.onclick=()=>edit(w)
    $('gallery').append(b)
  }
  initModes('modes',gallery);initModes('editorModes',update)
  setupGenerator()
  if(!recipe&&location.hash==='#motion'&&works.some(w=>w.t.movie)){gallery('motion');return}
  gallery(mode)
  if(recipe&&checkRecipe(recipe)){
    const w=works.find(w=>w.t.id===recipe.template)
    if(custom)w.owned=await loadImage(custom)
    w.r=recipe;edit(w)
  }else openSkill()
}
start().catch(e=>{$('error').textContent=tr('加载试样失败。')+e.message})
