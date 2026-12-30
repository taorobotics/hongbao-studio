// Warm reflections travel from the ram's brow around the coil, then into the clouds.
function makeGilt(canvas, base) {
  const g = canvas.getContext('2d')
  const tau = Math.PI * 2
  // Restrict the travelling highlights to reflective gold ridges in the drawing.
  // Build the optical mask once so the lacquer and deep engraved lines stay dark.
  const foil = document.createElement('canvas')
  foil.width = base.width
  foil.height = base.height
  const f = foil.getContext('2d')
  f.drawImage(base, 0, 0)
  const data = f.getImageData(0, 0, foil.width, foil.height)
  const p = data.data
  for (let i = 0; i < p.length; i += 4) {
    const coverage = Math.min(1, Math.max(0, (p[i + 1] - 36) / 122))
    p[i] = 255
    p[i + 1] = 227
    p[i + 2] = 142
    p[i + 3] = 255 * coverage * coverage
  }
  f.putImageData(data, 0, 0)
  // Unequal cubic segments are sampled by arc length to keep the reflection smooth.
  function trace(d) {
    const path = document.createElementNS('http://www.w3.org/2000/svg', 'path')
    path.setAttribute('d', d)
    const len = path.getTotalLength()
    return t => path.getPointAtLength(len * Math.min(1, Math.max(0, t)))
  }
  const horn = trace('M294 658 Q360 573 470 615 C630 487 836 599 813 777 C797 945 563 930 595 807 C618 738 709 776 673 813')
  const cloud = trace('M126 1042 C195 988 254 1003 271 931 Q310 882 381 894 Q391 857 430 855 Q512 830 447 750')
  const mane = trace('M437 1030 Q460 952 503 977 Q538 1075 632 1048 Q743 990 847 1038 Q924 1066 962 1131')
  const lens = document.createElement('canvas')
  lens.width = 960
  lens.height = 1280
  const l = lens.getContext('2d')
  function bloom(ctx, x, y, r, alpha, colour) {
    const light = ctx.createRadialGradient(x, y, 0, x, y, r)
    light.addColorStop(0, colour)
    light.addColorStop(.42, '#ffc65055')
    light.addColorStop(1, '#ff902400')
    ctx.globalAlpha = alpha
    ctx.fillStyle = light
    ctx.fillRect(x-r, y-r, 2*r, 2*r)
  }
  function spark(x, y, r, a, angle) {
    g.save()
    bloom(g, x, y, r*1.85, a*.83, '#fff6c2')
    g.translate(x,y)
    g.rotate(angle)
    g.scale(r, r*.74)
    g.globalAlpha = a
    g.fillStyle = '#fffce2'
    g.beginPath()
    g.moveTo(1,0)
    for (let i = 0; i < 4; ++i) {
      g.bezierCurveTo(.1,.05,.05,.1,0,1)
      g.rotate(Math.PI/2)
    }
    g.fill()
    g.restore()
  }
  function reflection(route, progress, strength, radius) {
    if (progress <= 0 || progress >= 1) return
    const fade = Math.min(1, progress*7, (1-progress)*6)
    const speed = progress + Math.sin(tau*(progress-.5))*.045
    const {x,y} = route(speed)
    const prev = route(speed-.009)
    const angle = Math.atan2(y-prev.y,x-prev.x)
    l.save()
    l.translate(x,y)
    l.rotate(angle)
    l.scale(.65,1.38)
    bloom(l,0,0,radius*1.7,fade*strength,'#fffbe3')
    bloom(l,0,0,radius*.8,fade*strength,'#ffffff')
    l.restore()
    bloom(g,x,y,radius*1.2,fade*.34*strength,'#ffdb6c')
  }
  let seed = 2712
  const rand = () => (seed = (Math.imul(seed, 1664525) + 1013904223) >>> 0) / 4294967296
  const flecks = Array.from({length:52}, (_,i) => ({
    x: i%2 ? 10+rand()*260 : 718+rand()*275,
    y: 565+rand()*625, phase: rand(), size: 2+rand()**3*11,
    drift: 56+rand()*120, spin: rand()*tau
  }))
  const facets = [[139,707,.08,22],[388,604,.14,24],[584,540,.23,46],[783,609,.33,36],
                  [853,755,.41,32],[766,901,.51,39],[594,863,.57,23],[643,757,.635,31],
                  [183,991,.47,21],[478,829,.77,24],[536,914,.70,25],[835,1074,.90,35]]
  return t => {
    g.globalCompositeOperation = 'screen'
    l.clearRect(0,0,960,1280)
    reflection(horn, (t-.02)/.68, 1, 118)
    reflection(cloud, (t-.37)/.47, .74, 116)
    reflection(mane, ((t+.42)%1)/.45, .94, 139)
    l.save()
    l.globalCompositeOperation = 'destination-in'
    l.drawImage(foil,0,0)
    l.restore()
    g.globalAlpha = 1
    g.drawImage(lens,0,0)
    for (const [x,y,peak,r] of facets) {
      const phase = Math.abs((t-peak+1.5)%1-.5)
      if (phase<.105) {
        const q = Math.cos(phase/.105*Math.PI/2)**3
        spark(x,y,r*(.46+.64*q),q,-.38+.5*q)
      }
    }
    // Thin, tumbling pieces of gold leaf lift in a warm updraft at the edges.
    for (const flake of flecks) {
      const u = (t+flake.phase)%1, a = u*tau+flake.spin
      const x = flake.x + 35*Math.sin(a) + (flake.x>480 ? 45 : -45)*(u-.5)
      const y = flake.y - u*flake.drift
      const edge = Math.min(1, Math.max(0, Math.max(203-x,x-770,y-775)/40))
      const face = Math.cos(2*a)
      g.save()
      g.translate(x,y)
      g.rotate(a*.86)
      g.scale(flake.size, flake.size*(.11+.42*Math.abs(face)))
      g.globalAlpha = edge * Math.sin(u*Math.PI)**2*(.48+.5*Math.abs(face))
      g.fillStyle = face<0 ? '#f7a836' : '#ffe69c'
      g.beginPath()
      g.moveTo(-1,0);g.lineTo(.28,-.84);g.lineTo(1,.14);g.lineTo(-.1,.77)
      g.closePath();g.fill()
      g.fillStyle = '#fff0b1'
      g.beginPath();g.moveTo(-1,0);g.lineTo(.28,-.84);g.lineTo(.06,.05);g.fill()
      g.restore()
    }
  }
}
