<script setup lang="ts">
/**
 * The home hero's living backdrop, built from the logo's own elements:
 * a turning galaxy spiral, four-point stars, three sweeping lines and a tower
 * whose gold bars rise like steel being set.
 *
 * - Plays its build sequence once, then idles (stars twinkle, galaxy turns).
 * - Mirrors for left-to-right languages so the art always sits opposite the text.
 * - `overlay` draws only lines and stars, for use over a photo or video.
 * - Pauses when off-screen or in a background tab; caps pixel density.
 * - Reduced motion: draws the finished scene once, with no movement.
 */
const props = withDefaults(defineProps<{ mirrored?: boolean; overlay?: boolean }>(), {
  mirrored: false,
  overlay: false,
})

const canvas = ref<HTMLCanvasElement | null>(null)

onMounted(() => {
  const el = canvas.value
  const ctx = el?.getContext('2d')
  if (!el || !ctx) return

  const reduce = window.matchMedia('(prefers-reduced-motion: reduce)').matches
  let W = 0
  let H = 0
  let narrow = false
  let raf = 0
  let start = performance.now()
  let onScreen = true
  type Star = { x: number; y: number; r: number; p: number; gold: boolean }
  type Dust = { a: number; d: number; s: number; gold: boolean; tw: number }
  let stars: Star[] = []
  let dust: Dust[] = []

  const seeded = (seed: number) => {
    let s = seed
    return () => (s = (s * 16807) % 2147483647) / 2147483647
  }
  const ease = (t: number) => 1 - Math.pow(1 - Math.min(Math.max(t, 0), 1), 4)

  function layout() {
    const r = el!.getBoundingClientRect()
    W = r.width
    H = r.height
    narrow = W < 768
    const dpr = Math.min(window.devicePixelRatio || 1, narrow ? 1.5 : 2)
    el!.width = Math.round(W * dpr)
    el!.height = Math.round(H * dpr)
    ctx!.setTransform(dpr, 0, 0, dpr, 0, 0)
    const rnd = seeded(7)
    stars = Array.from({ length: Math.round((W * H) / (narrow ? 7000 : 5200)) }, () => ({
      x: rnd() * W,
      y: rnd() * H * 0.9,
      r: rnd() * 1.1 + 0.25,
      p: rnd() * 6.28,
      gold: rnd() > 0.82,
    }))
    const g = seeded(11)
    dust = Array.from({ length: Math.min(narrow ? 380 : 900, Math.round(W * 0.8)) }, () => {
      const arm = g() > 0.5 ? 0 : Math.PI
      const t = Math.pow(g(), 0.7) * 3.4
      return { a: arm + t * 1.85 + (g() - 0.5) * 0.5, d: 8 + t * 34 + (g() - 0.5) * 14, s: g() * 1.5 + 0.3, gold: g() > 0.9, tw: g() * 6.28 }
    })
  }

  function partial(p0: number[], p1: number[], p2: number[], p3: number[], t: number) {
    const lerp = (a: number[], b: number[]) => [a[0]! + (b[0]! - a[0]!) * t, a[1]! + (b[1]! - a[1]!) * t]
    const a = lerp(p0, p1)
    const b = lerp(p1, p2)
    const c = lerp(p2, p3)
    const d = lerp(a, b)
    const e = lerp(b, c)
    return [p0, a, d, lerp(d, e)] as number[][]
  }

  function fourStar(x: number, y: number, s: number) {
    ctx!.beginPath()
    ctx!.moveTo(x, y - s)
    ctx!.quadraticCurveTo(x, y, x + s, y)
    ctx!.quadraticCurveTo(x, y, x, y + s)
    ctx!.quadraticCurveTo(x, y, x - s, y)
    ctx!.quadraticCurveTo(x, y, x, y - s)
    ctx!.fill()
  }

  function draw(now: number) {
    const c = ctx!
    const t = reduce ? 99 : (now - start) / 1000
    c.save()
    c.clearRect(0, 0, W, H)
    if (props.mirrored) {
      c.translate(W, 0)
      c.scale(-1, 1)
    }

    // Composition: art on the left in Arabic (mirrored for English). On phones
    // it sits lower and behind the text.
    const L = narrow
      ? { gx: 0.24, gy: 0.82, tx: 0.55, top: 0.64, lineEnd: 0.66, lineTop: 0.58 }
      : { gx: 0.15, gy: 0.42, tx: 0.25, top: 0.2, lineEnd: 0.34, lineTop: 0.12 }
    const scale = Math.min(W, H) / (narrow ? 420 : 520)

    if (!props.overlay) {
      const sky = c.createRadialGradient(W * L.gx, H * L.gy, 0, W * L.gx, H * L.gy, Math.max(W, H) * 0.85)
      sky.addColorStop(0, '#16407c')
      sky.addColorStop(0.35, '#0b1f5c')
      sky.addColorStop(1, '#050f33')
      c.fillStyle = sky
      c.fillRect(0, 0, W, H)
    }

    for (const s of stars) {
      const a = 0.35 + 0.35 * Math.sin(t * 1.3 + s.p)
      c.fillStyle = s.gold ? `rgba(207,174,99,${a})` : `rgba(196,214,234,${a})`
      c.fillRect(s.x, s.y, s.r, s.r)
    }

    if (!props.overlay) {
      // Galaxy
      const gx = W * L.gx
      const gy = H * L.gy
      const appear = ease(t / 1.4)
      const rot = t * 0.06
      for (const p of dust) {
        const ang = p.a + rot
        const d = p.d * scale * (0.6 + 0.4 * appear)
        const x = gx + Math.cos(ang) * d * 1.35
        const y = gy + Math.sin(ang) * d * 0.62
        const a = Math.min(1, appear * (0.7 + 0.3 * Math.sin(t * 2 + p.tw)) * (1.15 - p.d / 150))
        c.fillStyle = p.gold ? `rgba(220,190,120,${a})` : `rgba(120,170,230,${a})`
        c.fillRect(x, y, p.s * 1.6, p.s * 1.6)
      }
      const core = c.createRadialGradient(gx, gy, 0, gx, gy, 40 * scale)
      core.addColorStop(0, `rgba(190,215,255,${0.55 * appear})`)
      core.addColorStop(1, 'rgba(190,215,255,0)')
      c.fillStyle = core
      c.beginPath()
      c.arc(gx, gy, 40 * scale, 0, 6.29)
      c.fill()

      // Tower: thin architectural outline + rising gold bars
      const tx = W * L.tx
      const base = H * 0.99
      const top = H * L.top
      const tt = ease((t - 0.5) / 1.3)
      c.lineWidth = 1.4
      c.strokeStyle = 'rgba(79,134,184,0.85)'
      const rise = (target: number) => base - (base - target) * tt
      c.beginPath()
      c.moveTo(tx, base)
      c.lineTo(tx, Math.max(rise(top + 40 * scale), top + 40 * scale))
      if (tt > 0.85) c.lineTo(tx + 34 * scale, top)
      c.moveTo(tx + 34 * scale, base)
      c.lineTo(tx + 34 * scale, Math.max(rise(top), top))
      if (tt > 0.9) {
        c.moveTo(tx + 34 * scale, top)
        c.lineTo(tx + 74 * scale, top + 46 * scale)
      }
      c.moveTo(tx + 74 * scale, base)
      c.lineTo(tx + 74 * scale, Math.max(rise(top + 46 * scale), top + 46 * scale))
      c.stroke()
      const bt = ease((t - 1.0) / 1.2)
      for (const [bx, hgt, w] of [
        [tx + 12 * scale, 0.62, 9],
        [tx + 50 * scale, 0.55, 7],
      ] as const) {
        const hh = (base - top) * hgt * bt
        const grad = c.createLinearGradient(0, base - hh, 0, base)
        grad.addColorStop(0, '#e7cd8b')
        grad.addColorStop(1, '#9a7a31')
        c.fillStyle = grad
        c.fillRect(bx, base - hh, w * scale, hh)
      }
    }

    // The three sweeping lines
    const lines = [
      { rgb: '29,85,146', w: 18, d: 0 },
      { rgb: '79,134,184', w: 10, d: 0.12 },
      { rgb: '207,174,99', w: 4, d: 0.24 },
    ]
    lines.forEach((l, i) => {
      const k = ease((t - l.d) / 1.6)
      if (k <= 0) return
      const off = i * (narrow ? 0.07 : 0.055)
      const p0 = [W * (-0.08 + off), H * 1.05]
      const p1 = [W * (L.lineEnd - 0.2 + off), H * (0.95 - off * 0.3)]
      const p2 = [W * (L.lineEnd - 0.11 + off), H * (0.7 - off)]
      const p3 = [W * (L.lineEnd + off), H * (L.lineTop + off * 1.4)]
      const [a, b, cc, d] = partial(p0, p1, p2, p3, k)
      const grad = c.createLinearGradient(p0[0]!, p0[1]!, p3[0]!, p3[1]!)
      grad.addColorStop(0, `rgba(${l.rgb},0)`)
      grad.addColorStop(0.3, `rgba(${l.rgb},1)`)
      grad.addColorStop(1, `rgba(${l.rgb},0.9)`)
      c.strokeStyle = grad
      c.lineWidth = l.w * scale
      c.lineCap = 'round'
      c.beginPath()
      c.moveTo(a![0]!, a![1]!)
      c.bezierCurveTo(b![0]!, b![1]!, cc![0]!, cc![1]!, d![0]!, d![1]!)
      c.stroke()
    })

    // Four-point stars from the logo, lighting up after the build
    const st = ease((t - 1.6) / 0.8)
    const big = narrow
      ? [[0.16, 0.66, 6, 1], [0.42, 0.7, 4, 0], [0.08, 0.92, 5, 1]]
      : [[0.2, 0.18, 9, 1], [0.25, 0.28, 5, 0], [0.07, 0.64, 6, 1], [0.33, 0.24, 4, 1], [0.05, 0.26, 4, 0]]
    for (const [x, y, s, gold] of big) {
      const tw = 0.6 + 0.4 * Math.sin(t * 2.2 + x! * 20)
      c.fillStyle = gold ? `rgba(225,195,125,${st * tw})` : `rgba(160,200,245,${st * tw})`
      fourStar(W * x!, H * y!, s! * scale * (0.8 + 0.2 * tw))
    }
    c.restore()

    if (!reduce && onScreen && !document.hidden) raf = requestAnimationFrame(draw)
  }

  const resume = () => {
    cancelAnimationFrame(raf)
    if (reduce) draw(0)
    else raf = requestAnimationFrame(draw)
  }

  const ro = new ResizeObserver(() => {
    layout()
    resume()
  })
  ro.observe(el)
  const io = new IntersectionObserver(([e]) => {
    onScreen = !!e?.isIntersecting
    if (onScreen) resume()
  })
  io.observe(el)
  const onVisibility = () => !document.hidden && resume()
  document.addEventListener('visibilitychange', onVisibility)

  layout()
  start = performance.now()
  resume()

  onBeforeUnmount(() => {
    cancelAnimationFrame(raf)
    ro.disconnect()
    io.disconnect()
    document.removeEventListener('visibilitychange', onVisibility)
  })
})
</script>

<template>
  <canvas ref="canvas" class="block size-full" aria-hidden="true" />
</template>
