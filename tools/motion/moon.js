// 青山共月 · 鹤渡金轮。The original painting stays untouched beneath the motion.
function makeMoon(canvas, base) {
  const g = canvas.getContext('2d'), tau = Math.PI * 2
  const {sin, cos, pow} = Math
  let seed = 20270206
  const random = () => ((seed = (Math.imul(seed,1664525)+1013904223) >>> 0) / 4294967296)
  const smooth = x => x <= 0 ? 0 : x >= 1 ? 1 : x * x * (3 - 2 * x)

  // Only these translucent washes are cached, never pixels from the original.
  function mist() {
    const c = document.createElement('canvas')
    c.width=560; c.height=136
    const m = c.getContext('2d')
    for (let i=0; i<90; i++) {
      const u=random(), w=sin(Math.PI*u)
      m.save()
      m.translate(112+336*u,68-sin(u*10)*9+w*(random()-.5)*42)
      m.scale(32+random()*78,3+random()*26)
      const fog=m.createRadialGradient(0,0,0,0,0,1)
      fog.addColorStop(0,'rgba(243,255,235,'+(.19*w)+')')
      fog.addColorStop(1,'rgba(190,244,227,0)')
      m.fillStyle=fog; m.fillRect(-1,-1,2,2)
      m.restore()
    }
    return c
  }
  const banks = [
    [805,636,524,101,70,.53,.2], [213,603,400,77,-61,.39,2.2],
    [800,946,397,115,-65,.54,4.3], [742,1124,333,94,58,.61,2.6],
    [750,1250,594,180,-86,.56,1.1]
  ].map(args=>[mist(), ...args])
  const glints = Array.from({length:56},(_,i)=>[
    480+(i%2 ? 1 : -1)*(314+130*random()),81+random()*670,
    random(),25+random()*61,1.3+random()*2.3,i%8===0
  ])
  function halo(x,y,r,color,alpha) {
    const light=g.createRadialGradient(x,y,0,x,y,r)
    light.addColorStop(0,color+'ff')
    light.addColorStop(.25,color+'78')
    light.addColorStop(1,color+'00')
    g.globalAlpha=alpha; g.fillStyle=light
    g.fillRect(x-r,y-r,2*r,2*r)
  }
  const spark = new Path2D('M0 -1Q.09 -.11 .86 0Q.09 .11 0 1Q-.09 .11 -.86 0Q-.09 -.11 0 -1Z')
  function star(x,y,r,opacity) {
    halo(x,y,r*2.8,'#ffcf69',.45*opacity)
    g.save(); g.globalAlpha=opacity
    g.translate(x,y); g.scale(r*.8,r)
    g.fillStyle='#ffefae'; g.fill(spark)
    g.restore()
  }
  // Flying cranes. Elbow, wrist and pinions move in sequence during each stroke.
  const legs = new Path2D('M-47 5L-15 2L-44 7')
  const neck = new Path2D('M4 0C18 -2 24 -5 32 -5')
  const body = new Path2D('M-25 1Q3 -10 10 -1Q4 8 -25 1M31 -7L48 -5L31 -3Z')
  function crane(u,offset,scale,beats,phase) {
    const a=(u*beats+phase)*tau
    const y=595-u*72-32*sin(Math.PI*u)+offset+3*sin(a-.8)
    g.save()
    g.translate(316+u*609,y)
    g.rotate(-.11-.16*cos(u*Math.PI)+.035*sin(a)); g.scale(scale,scale)
    g.globalAlpha=smooth(u/.2)*smooth((1-u)/.19)
    const ink='#173c40'
    function wing(side) {
      const t=a+side*.28, elbow=-17*cos(t)-3
      const wrist=elbow-15*cos(t-.55), tip=wrist-15*cos(t-.93)
      const reach=-23-side*12-7*sin(t)
      g.beginPath(); g.moveTo(6,1)
      g.quadraticCurveTo(11-side*5,elbow,-2-side*5,wrist)
      g.quadraticCurveTo(reach*.5,tip,reach,tip)
      g.lineTo(reach+7,tip*.87); g.lineTo(reach-2,tip*.9+1)
      g.quadraticCurveTo(reach+7,wrist,-16,elbow)
      g.lineTo(-12,1); g.closePath()
      const plume=g.createLinearGradient(1,2,reach,tip)
      plume.addColorStop(0,side===1?'#e6e4b3':'#74918a')
      plume.addColorStop(.49,side===1?'#7e9483':'#456f69')
      plume.addColorStop(.57,ink)
      g.fillStyle=plume; g.fill()
    }
    wing(-1)
    g.strokeStyle=ink; g.lineWidth=1.4; g.stroke(legs)
    g.lineWidth=3.1; g.stroke(neck)
    g.fillStyle=ink; g.fill(body)
    g.beginPath(); g.ellipse(32,-5,4.5,3.1,-.15,0,tau); g.fill()
    g.fillStyle='#ae4531'
    g.beginPath(); g.ellipse(32,-7,2.9,1.4,0,0,tau); g.fill()
    wing(1); g.restore()
  }
  // Follow both steep cascades with short strands that dissolve in the spray.
  function falls(t,x,y,width,height) {
    g.save(); g.translate(x,y)
    g.lineCap='round'; g.strokeStyle='#edfff8'
    for (let k=0;k<14;k++) {
      const s=(k*.618+t*(3+k%2))%1, offset=k/13
      const pathX=f=>width*offset-21*Math.sqrt(f)-f*4+1.3*sin(f*9+k)
      const pathY=f=>(1-offset)*16+height*f
      g.globalAlpha=.62*pow(sin(s*Math.PI),2)
      g.lineWidth=1.4+(k%3)*.85
      g.beginPath(); g.moveTo(pathX(s),pathY(s))
      g.lineTo(pathX(s+.13),pathY(s+.13)); g.stroke()
    }
    g.restore()
  }
  return t=>{
    const a=tau*t
    g.save(); g.globalCompositeOperation='screen'
    const breath=(1+sin(a-1.2))*.5
    halo(583,641,294+breath*70,'#ffd86f',.13+breath*.36)
    // A bright point draws a fine thread of gold along the moon.
    const angle=-2.64+2.15*t, fade=pow(sin(t*Math.PI),2)
    for (let i=1;i<=44;i++) {
      const v=angle-i*.011
      halo(579+221*cos(v),712+221*sin(v),12,'#ffce64',.43*(1-i/45)*fade)
    }
    const sx=579+221*cos(angle), sy=712+221*sin(angle)
    halo(sx,sy,104,'#ffdf89',fade*.96); star(sx,sy,29,fade)
    for(const [x,y,phase,distance,r,large] of glints) {
      const u=(t+phase)%1, shine=pow(sin(u*Math.PI),3)
      const left=x+sin((u+phase)*tau)*13, top=y-u*distance
      if(large) star(left,top,r*(1.6+shine*4),.94*shine)
      else {
        g.globalAlpha=.9*shine; g.fillStyle='#ffe698'
        g.beginPath(); g.arc(left,top,r,0,tau); g.fill()
      }
    }
    g.globalCompositeOperation='source-over'
    crane((t+.38)%1,0,1.02,6,.2)
    crane((t+.21)%1,40,.78,7,.46)
    crane((t+.055)%1,-13,.59,7,.02)
    falls(t,760,1009,51,95); falls(t,789,1147,49,125)
    for(const [strip,x,y,w,h,drift,opacity,p] of banks) {
      g.globalAlpha=opacity*(.82+.18*sin(a-p))
      g.drawImage(strip,x-w/2+drift*sin(a+p),y-h/2+7*cos(a-p),w,h)
    }
    g.restore()
  }
}
