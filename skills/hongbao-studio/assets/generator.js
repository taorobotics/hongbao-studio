// Keys live only in the open form. No provider is contacted on page load.
function setupGenerator(){
  const creator=$('creator'), form=$('artForm'), key=$('apiKey'), idea=$('idea')
  const local=document.body.hasAttribute('data-local-api')
  const services={
    lino:['https://linoroute.com/v1','gpt-image-2','https://linoroute.com/'],
    openai:['https://api.openai.com/v1','gpt-image-2.6-flare','https://platform.openai.com/api-keys'],
    custom:['','','']
  }
  let work=works[0], result=null, active=null
  class Notice extends Error {}
  const fail=message=>{throw new Notice(message)}
  function note(msg,bad=false){
    $('aiNote').textContent=msg
    $('aiNote').classList.toggle('problem',bad)
  }
  function forget(){
    key.type='password';key.value='';$('reveal').textContent=tr('显示')
  }
  function service(){
    return services[$('provider').value]
  }
  function endpoint(){
    if(local)return new URL('/v1/images/generations',location.origin)
    let url
    try{url=new URL(service()[0]||$('base').value.trim())}catch{return null}
    const loopback=['localhost','127.0.0.1','[::1]'].includes(url.hostname)
    if(url.protocol!=='https:'&&!(loopback&&url.protocol==='http:'))return null
    if(url.username||url.password||url.search||url.hash||/sk-[a-z0-9_-]{8,}/i.test(url.pathname))return null
    url.pathname=url.pathname.replace(/\/+$/,'')
    if(!url.pathname.endsWith('/images/generations'))url.pathname=url.pathname.replace(/\/$/,'')+'/images/generations'
    return url
  }
  function privacy(){
    const host=local?document.body.dataset.serviceHost:endpoint()?.host
    $('privacy').textContent=host
      ?tr('提交后将绘图提示词发送至 ')+host+tr('，不上传原图。')+(local?tr('密钥由本地服务读取。'):tr('密钥在关闭窗口时清除。'))+tr('服务商可能收费。')
      :tr('请填写可信的 HTTPS 接口地址。密钥仅供本次使用，服务商可能收费。')
  }
  function configure(){
    forget()
    const [base,model,link]=service()
    $('baseField').hidden=local||!!base
    $('base').value=base
    $('model').value=local&&document.body.dataset.serviceHost==='api.openai.com'?services.openai[1]:model
    $('model').placeholder=tr('服务商的图片模型 ID')
    $('getKey').hidden=!link
    $('getKey').href=link
    $('keyField').hidden=local
    $('provider').parentElement.hidden=local
    $('model').parentElement.classList.toggle('wide',local)
    privacy()
  }
  function paint(){
    creator.toggleAttribute('data-complete',!!result)
    const w=result?result.work:work
    show({t:w.t,art:result?.img||w.art,r:result?result.recipe:makeRecipe(w.t)},$('sample'),'art')
    $('sampleName').textContent=result?tr('生成预览 · ')+w.t.title:tr('画风参考 · ')+w.t.title
    $('sample').setAttribute('aria-label',$('sampleName').textContent)
    for(const b of $('artStyles').children)b.setAttribute('aria-pressed',String(b.dataset.style===work.t.id))
    $('useArt').hidden=$('original').hidden=!result
    $('makeArt').textContent=result?tr('再生成一张'):tr('生成一张')
    $('makeArt').className=result?'ghost':'primary'
  }
  function choose(w){
    if(!idea.value.trim()||idea.value===work.t.idea)idea.value=w.t.idea||''
    work=w;result=null
    $('manualPrompt').hidden=$('manualArt').hidden=true
    note('');paint()
  }
  function prompt(){
    const text=idea.value.trim()
    if(!text)fail(tr('请先描述想画的场景。'))
    if(/sk-[a-z0-9_-]{10,}/i.test(text)||(key.value.trim().length>5&&text.includes(key.value.trim())))
      fail(tr('描述中可能包含密钥。请移除后再继续。'))
    return [
      tr('为丁未羊年创作一幅竖版满幅插画，作为微信红包的纯图封面。'),
      tr('场景：')+text,tr('画风：')+(work.t.style||work.t.medium),
      tr('主体集中在画面中下部，脸和特征落在画面高度 48% 到 70% 之间，四周预留裁切空间。上方三分之一保持同色系低细节留白，底部正中留空。'),
      tr('只画插画本身，不画实体红包、边框、按钮、头像或手机界面。画面不要出现文字、数字、标志、签名和水印。')
    ].join('\n')
  }
  function request(){
    const url=endpoint(), token=key.value.trim(), model=$('model').value.trim()
    if(!url)fail(tr('请填写 HTTPS API 基址，例如 https://example.com/v1。仅本机允许 HTTP。'))
    if(!/^[a-z0-9._:/-]{1,128}$/i.test(model)||/^sk-/i.test(model))fail(tr('请输入服务商提供的图片模型 ID。'))
    if(!local&&!/^[!-~]{1,2048}$/.test(token))fail(tr('请填写所选服务商的 API Key，检查是否含有空格。'))
    const body=JSON.stringify({model,prompt:prompt(),size:$('size').value,n:1})
    if(!local&&token.length>5&&(url.href.includes(token)||body.includes(token)))fail(tr('密钥只能填在 API Key 栏。'))
    const headers={'Content-Type':'application/json'}
    if(!local)headers.Authorization='Bearer '+token
    return {url,headers,body}
  }
  const sizes={image:15*1024*1024,json:22*1024*1024}
  async function limited(response,max){
    if(!response.body)fail(tr('图片服务未返回内容。'))
    const reader=response.body.getReader(), parts=[]
    let n=0
    for(;;){
      const {value,done}=await reader.read()
      if(done)break
      n+=value.byteLength
      if(n>max){
        await reader.cancel()
        fail(tr('返回内容过大，请减小生成尺寸。图片上限为 15 MiB。'))
      }
      parts.push(value)
    }
    return new Blob(parts)
  }
  function serviceError(status){
    if(status===401||status===403)return tr('密钥或模型权限有误，请核对服务商、API Key 和图片模型。')
    if(status===402)return tr('图片服务余额不足，请检查计费账户。')
    if(status===404)return tr('找不到生图接口，请核对基址和图片模型。')
    if(status===429)return tr('请求过于频繁或额度不足，请检查用量后再试。')
    if(status===503&&local)return tr('请确认已设置 HONGBAO_API_KEY 并重启本地服务，或稍后再试。')
    if(status>=500)return tr('图片服务暂时不可用，请稍后再试。')
    return tr('生成请求被拒绝，请检查模型、尺寸和描述。')
  }
  async function readArt(item,options){
    if(typeof item?.b64_json==='string'){
      const data=item.b64_json.replace(/^data:image\/(png|jpeg|webp);base64,/i,'')
      let raw
      try{raw=atob(data)}catch{fail(tr('图片数据损坏，请检查服务商的响应格式。'))}
      return new Blob([Uint8Array.from(raw,c=>c.charCodeAt(0))])
    }
    if(typeof item?.url!=='string')fail(tr('服务未返回图片。请确认所选模型支持 Images API。'))
    let url
    try{url=new URL(item.url)}catch{fail(tr('服务返回的图片链接无效。'))}
    if(url.protocol!=='https:'||url.username||url.password||
       (key.value.length>5&&url.href.includes(key.value.trim())))fail(tr('图片地址必须是独立的 HTTPS 链接。'))
    // Signed image URLs are fetched separately, without the provider credential.
    let response
    try{response=await fetch(url,options)}catch{
      if(options.signal.aborted)throw new Error()
    }
    if(!response?.ok){
      if(!options.signal.aborted){$('manualArt').href=url.href;$('manualArt').hidden=false}
      fail(tr('服务已返回图片链接，但浏览器无法读取。可手动保存，无需重复生成。'))
    }
    return limited(response,sizes.image)
  }
  async function generate(spec,signal){
    const options={signal,credentials:'omit',redirect:'error',referrerPolicy:'no-referrer',cache:'no-store'}
    const response=await fetch(spec.url,{...options,method:'POST',headers:spec.headers,body:spec.body})
    if(!response.ok)fail(response.status+' · '+serviceError(response.status))
    const json=await limited(response,sizes.json)
    let data
    try{data=JSON.parse(await json.text())}catch{fail(tr('预期收到图片 JSON，请检查 API 基址。'))}
    const bytes=await readArt(data?.data?.[0],options)
    if(bytes.size>sizes.image)fail(tr('原图大于 15 MiB，请减小生成尺寸。'))
    const head=new Uint8Array(await bytes.slice(0,12).arrayBuffer())
    const tag=String.fromCharCode(...head)
    const ext=tag.startsWith('\x89PNG\r\n\x1a\n')?'png':tag.startsWith('\xff\xd8\xff')?'jpg':
      tag.startsWith('RIFF')&&tag.slice(8)==='WEBP'?'webp':null
    if(!ext)fail(tr('服务返回的文件不是 PNG、JPG 或 WebP 图片。'))
    const blob=bytes.slice(0,bytes.size,ext==='jpg'?'image/jpeg':'image/'+ext)
    const src=URL.createObjectURL(blob)
    try{
      const img=await loadImage(src)
      if(img.width*img.height>20_000_000)fail(tr('像素过高，请选择较小的生成尺寸。'))
      // The prompt already reserved space for a greeting. Avoid shifting the face down twice.
      const recipe={...makeRecipe(work.t),art:'custom',space:0}
      return {img,blob,ext,work,recipe}
    }catch(error){
      if(error instanceof Notice)throw error
      fail(tr('无法解码返回的图片，请检查服务商的图片格式。'))
    }finally{URL.revokeObjectURL(src)}
  }
  function busy(value){
    $('artFields').disabled=$('makeArt').disabled=$('useArt').disabled=value
    $('stopArt').hidden=!value
    form.setAttribute('aria-busy',String(value))
    if(!value)paint()
  }
  function cancel(){
    active?.abort()
    active=null
    busy(false)
  }
  for(const w of works){
    const b=document.createElement('button')
    b.textContent=w.t.medium;b.type='button';b.dataset.style=w.t.id
    b.onclick=()=>choose(w)
    $('artStyles').append(b)
  }
  $('generate').disabled=false
  $('generate').onclick=()=>{
    if(!result)choose(work)
    else{note(tr('上次生成的画稿仍可保存。'));paint()}
    creator.showModal()
    creator.scrollTop=0
  }
  creator.onclose=()=>{
    if(creator.open)return
    cancel();forget()
    $('manualArt').removeAttribute('href')
    if(location.hash==='#generate')history.replaceState(null,'',location.pathname+location.search)
  }
  window.addEventListener('pagehide',()=>{active?.abort();forget()})
  $('provider').onchange=configure
  $('base').oninput=()=>{forget();privacy()}
  $('forget').onclick=()=>{forget();key.focus()}
  $('reveal').onclick=()=>{
    key.type=key.type==='text'?'password':'text'
    $('reveal').textContent=key.type==='text'?tr('隐藏'):tr('显示')
  }
  idea.oninput=()=>{$('manualPrompt').hidden=true}
  $('copyIdea').onclick=async()=>{
    let text
    try{text=prompt()}catch(error){note(error.message,true);return}
    try{await navigator.clipboard.writeText(text);note(tr('绘图提示词已复制，可在其他生图工具中使用。'))}
    catch{
      $('manualPrompt').value=text;$('manualPrompt').hidden=false;$('manualPrompt').select()
      note(tr('已选中完整提示词，请手动复制。'))
    }
  }
  $('stopArt').onclick=()=>{
    cancel()
    note(tr('已停止等待。服务商可能已开始生成并计费，请先核对用量。'))
  }
  form.onsubmit=async event=>{
    event.preventDefault()
    if(active)return
    let spec
    try{spec=request()}catch(error){note(error.message,true);return}
    const controller=new AbortController()
    active=controller
    const timer=setTimeout(()=>controller.abort(),180000)
    $('manualArt').hidden=true
    $('manualArt').removeAttribute('href')
    busy(true);note(tr('正在生成，一次只请求一张。请保持页面打开。'))
    try{
      const next=await generate(spec,controller.signal)
      if(active!==controller)return
      result=next
      note(tr('生成完成。保存原图可在下次导入配方时继续编辑。'))
      if(matchMedia('(max-width: 660px)').matches)creator.scrollTop=0
    }catch(error){
      if(active!==controller)return
      note(controller.signal.aborted?tr('等待超过 3 分钟。请先核对用量再重试。'):
        error instanceof Notice?error.message:tr('无法连接图片服务。请检查网络和跨域设置，或用源码包的 tools/local_studio.py 启动本地服务。'),true)
    }finally{
      clearTimeout(timer)
      if(active===controller){active=null;busy(false)}
    }
  }
  $('original').onclick=()=>download(result.blob,result.work.t.id+'-original.'+result.ext)
  $('useArt').onclick=()=>{
    if(!result||active)return
    const w=result.work
    w.owned=result.img
    w.r={...result.recipe,wish:checkRecipe(w.r)?w.r.wish:w.t.wish}
    creator.close()
    if(mode==='motion')gallery('open')
    edit(w,'open')
    $('editNote').textContent=tr('已套用生成图。检查头像和祝福位置，再下载纯图封面。')
  }
  configure()
}
