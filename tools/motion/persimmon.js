/* Spring breeze. Only the spun-wool blossoms and loose fibres are rendered here. */
function makePersimmon(canvas, base) {
  const g = canvas.getContext('2d')
  const tau = 2 * Math.PI
  const { sin, cos } = Math
  let seed = 20270206
  const rand = () => ((seed = Math.imul(seed, 1664525) + 1013904223 >>> 0) / 4294967296)
  const smooth = x => (x = Math.max(0, Math.min(1, x)), x * x * (3 - 2 * x))
  const palette = [
    ['#fff9da', '#ffdfa1', '#e58847', '#ba4516'],
    ['#fff0d6', '#ffa585', '#e54932', '#a42c1b'],
    ['#ffa17b', '#f84a34', '#ce2416', '#81170c']
  ]

  // Cache hand-spun strands once. Loose ends extend slightly beyond the felt.
  function petal(colors) {
    const c = document.createElement('canvas')
    c.width = c.height = 156
    const p = c.getContext('2d')
    p.translate(78, 78)
    const dye = p.createRadialGradient(-15, -25, 3, 0, -12, 67)
    for (let i = 0; i < 4; i++) dye.addColorStop([0, .48, .82, 1][i], colors[i])
    p.fillStyle = dye
    p.beginPath()
    p.moveTo(0, 56)
    p.bezierCurveTo(-68, 15, -54, -64, 0, -51)
    p.bezierCurveTo(51, -67, 68, 13, 0, 56)
    p.fill()
    p.lineCap = 'round'
    for (let i = 0; i < 720; i++) {
      const y = 106 * rand() - 51
      const angle = tau * rand()
      const w = 42 * Math.sqrt(Math.max(0, 1 - ((y + 1) / 55) ** 2)) * (1 - .006 * (y + 12))
      const x = (rand() * 2 - 1) * w
      const n = 5 + 8 * rand()
      const dx = n * sin(angle), dy = n * cos(angle)
      p.strokeStyle = rand() > .29 ? '#fff8d4' : colors[3]
      p.globalAlpha = .042 + .137 * rand()
      p.lineWidth = .5 + 1.3 * rand()
      p.beginPath()
      p.moveTo(x - dx, y - dy)
      p.quadraticCurveTo(x + dy, y - dx, x + dx, y + dy)
      p.stroke()
    }
    return c
  }
  const wool = palette.map(petal)
  const grain = Array.from({ length: 52 }, (_, i) => ({
    side: i % 2 ? 1 : -1, phase: rand(), start: rand() * 1220 - 80,
    distance: 125 + 210 * rand(), edge: rand() * 215, wave: 15 + rand() * 46,
    seed: rand() * tau, r: 1 + 3.5 * rand()
  }))
  // Each flight has its own arc, depth, spin and local wind. All wrap at zero opacity.
  // Side, horizontal inset, starting y, drop, loop phase, radius, dye, blossom, sway
  const flights = [
    [-1, 88,  30, 480, .13, 22, 1, 0, 60],
    [ 1, 96,  25, 485, .57, 27, 0, 0, 55],
    [-1, 94, 180, 390, .78, 35, 0, 1, 42],
    [ 1, 78, 230, 345, .32, 23, 1, 0, 42],
    [ 1,162, 408, 320, .82, 41, 2, 1, 70],
    [-1,160, 397, 326, .41, 27, 1, 0, 75],
    [-1, 58, 530, 428, .92, 25, 0, 0, 34],
    [ 1, 64, 577, 397, .09, 27, 0, 0, 42],
    [-1, 95, 736, 446, .28, 26, 2, 0, 52],
    [ 1, 88, 840, 445, .72, 42, 1, 0, 59],
    [-1,115, 970, 380, .66, 48, 1, 1, 75],
    [ 1,203,1010, 326, .37, 29, 0, 0, 80],
    [-1, 45,1000, 310, .04, 27, 0, 0, 64]
  ]

  function floret(dye, full, tilt, spin) {
    const count = full ? 5 : 1
    // Project the five individual petals around a tilted calyx. Draw the far ones first.
    const pieces = []
    for (let i = 0; i < count; i++) {
      const a = spin + tau * i / count
      const z = full ? sin(a) * sin(tilt) : 0
      pieces.push({ a, z })
    }
    pieces.sort((a, b) => a.z - b.z)
    for (const { a, z } of pieces) {
      g.save()
      if (full) {
        g.scale(1, Math.max(.38, cos(tilt)))
        g.rotate(a + Math.PI / 2)
        g.translate(0, -.52)
        g.scale(.53 + .07 * z, .56 + .05 * z)
      } else {
        g.rotate(a)
        g.scale(.22 + .78 * Math.abs(cos(tilt)), 1)
      }
      g.drawImage(wool[dye], -1.39, -1.39, 2.78, 2.78)
      g.restore()
    }
    if (!full) return
    g.save()
    g.scale(1, cos(tilt))
    for (let i = 0; i <= 5; i++) {
      const r = i === 5 ? 0 : .245
      const a = spin + tau * i / 5
      const x = r * cos(a), y = r * sin(a)
      g.strokeStyle = '#f7a530'
      g.lineWidth = .057
      g.beginPath(); g.moveTo(0, 0); g.lineTo(x, y); g.stroke()
      g.fillStyle = '#ffcf69'
      g.beginPath(); g.arc(x, y, .096, 0, tau); g.fill()
      g.fillStyle = '#fff4b9'
      g.beginPath(); g.arc(x - .031, y - .035, .043, 0, tau); g.fill()
    }
    g.restore()
  }

  function glint(x, y, r, strength) {
    if (strength < .003) return
    g.save()
    g.translate(x, y)
    g.globalAlpha = strength
    const halo = g.createRadialGradient(0, 0, 0, 0, 0, r)
    halo.addColorStop(0, '#ffffeb')
    halo.addColorStop(.28, '#ffe49ab5')
    halo.addColorStop(1, '#ffaf4b00')
    g.fillStyle = halo
    g.fillRect(-r, -r, 2*r, 2*r)
    g.rotate(.3)
    g.fillStyle = '#fffbdc'
    g.beginPath()
    g.moveTo(r * .7, 0)
    for (let i = 0; i < 4; i++) {
      g.rotate(Math.PI / 2)
      g.quadraticCurveTo(r * .06, -r * .06, r * .7, 0)
    }
    g.fill()
    g.restore()
  }
  return t => {
    for (const d of grain) {
      const u = (t + d.phase) % 1
      const a = u * tau + d.seed
      const offset = d.edge + d.wave * sin(a)
      const x = d.side < 0 ? offset : 960 - offset
      const y = d.start + d.distance * u + d.wave * .35 * cos(a)
      // Protect the greeting and both eyes, even in the smallest bubble crop.
      const margin = y < 480 || (y > 680 && y < 958) ? 145 : 292
      g.save()
      g.globalAlpha = .78 * sin(u * Math.PI) * smooth((margin - offset) / 35)
      g.translate(x, y)
      g.rotate(2 * a)
      g.fillStyle = '#ffeda8'
      g.beginPath(); g.ellipse(0, 0, d.r, .69 * d.r, 0, 0, tau); g.fill()
      g.restore()
    }
    for (const [side,inset,start,drop,phase,r,dye,full,sway] of flights) {
      const u = (t + phase) % 1, a = tau * u
      const angle = a + tau * phase
      const distance = inset + sway * (sin(angle) * .84 + sin(a * 2 + phase) * .16)
      const depth = .9 + .19 * sin(angle)
      const y = start + drop * (.84 * u + .16 * u * u) + .19 * sway * sin(angle * 2)
      const edge = 101 + 185 * smooth((y - 478) / 140)
      const offset = distance <= edge ? distance : edge + 12 * Math.tanh((distance - edge) / 12)
      const x = side < 0 ? offset : 960 - offset
      const size = r * depth
      g.save()
      g.globalAlpha = smooth(u / .15) * smooth((1 - u) / .18)
      g.translate(x, y)
      g.rotate(.56 * sin(angle) + side * .4)
      g.scale(size, size)
      const tilt = full ? .83 * sin(angle) : a * 1.6 + phase
      floret(dye, full, tilt, side * (.72 * a + phase * 4))
      g.restore()
    }
    const pulse = d => Math.pow(.5 + .5 * cos(tau * (t - d)), 12)
    glint(116, 646, 34, pulse(.12))
    glint(401, 554, 35, pulse(.43) * .85)
    glint(878, 775, 32, pulse(.76))
    glint(78, 904, 20, pulse(.93) * .65)
  }
}
