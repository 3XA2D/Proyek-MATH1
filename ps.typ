#set document(
  title: "Pemodelan Matematis Usaha Mekanik pada Gaya Berubah Berbasis Integral Tentu",
  author: "Arya Aditya Adiaksa",
)

// =============================================================================
// PALET — PUTIH MURNI
// =============================================================================
#let bg-canvas  = rgb("#ffffff")
#let bg-card    = rgb("#ffffff")
#let bg-soft    = rgb("#f4f2ec")
#let bg-logo    = rgb("#ffffff")
#let line-muted = rgb("#d8d0c1")
#let ink-dark   = rgb("#1a2233")
#let ink-gray   = rgb("#5a6376")

#let col-navy   = rgb("#26418f")
#let col-teal   = rgb("#1f6f66")
#let col-rose   = rgb("#a8324a")
#let col-amber  = rgb("#a8650b")
#let col-iris   = rgb("#5b3fa0")

// =============================================================================
// HALAMAN + HIASAN LATAR MELIMPAH
// =============================================================================
#set page(
  paper: "a3",
  margin: (x: 10mm, y: 9mm),
  fill: bg-canvas,
  background: [
    // ---- Grid tipis graph-paper ----
    #for i in range(1, 9) {
      place(top + left, dx: i * 95pt, dy: 0pt,
        line(start: (0pt, 0pt), end: (0pt, 1191pt),
          stroke: 0.3pt + col-navy.transparentize(94%)))
    }
    #for j in range(1, 13) {
      place(top + left, dx: 0pt, dy: j * 92pt,
        line(start: (0pt, 0pt), end: (841pt, 0pt),
          stroke: 0.3pt + col-navy.transparentize(94%)))
    }

    // ---- Border titik-titik di tepi halaman ----
    #place(top + left, dx: 4mm, dy: 4mm,
      rect(width: 289mm, height: 412mm,
        stroke: (paint: col-navy.transparentize(90%), thickness: 0.8pt, dash: (1pt, 5pt)),
        radius: 3pt))

    // ---- Sudut L-bar berwarna ----
    #place(top + left, dx: 0pt, dy: 0pt, rect(width: 240pt, height: 4pt, fill: col-amber))
    #place(top + left, dx: 0pt, dy: 0pt, rect(width: 4pt, height: 150pt, fill: col-amber))
    #place(top + right, dx: 0pt, dy: 0pt, rect(width: 240pt, height: 4pt, fill: col-navy))
    #place(top + right, dx: 0pt, dy: 0pt, rect(width: 4pt, height: 150pt, fill: col-navy))
    #place(bottom + right, dx: 0pt, dy: 0pt, rect(width: 240pt, height: 4pt, fill: col-teal))
    #place(bottom + right, dx: 0pt, dy: 0pt, rect(width: 4pt, height: 150pt, fill: col-teal))
    #place(bottom + left, dx: 0pt, dy: 0pt, rect(width: 240pt, height: 4pt, fill: col-iris))
    #place(bottom + left, dx: 0pt, dy: 0pt, rect(width: 4pt, height: 150pt, fill: col-iris))

    // ---- Bracket frame di 4 sudut ----
    #place(top + left, dx: 12pt, dy: 12pt, rect(width: 28pt, height: 1.5pt, fill: col-navy.transparentize(30%)))
    #place(top + left, dx: 12pt, dy: 12pt, rect(width: 1.5pt, height: 28pt, fill: col-navy.transparentize(30%)))
    #place(top + right, dx: -12pt, dy: 12pt, rect(width: 28pt, height: 1.5pt, fill: col-amber.transparentize(30%)))
    #place(top + right, dx: -12pt, dy: 12pt, rect(width: 1.5pt, height: 28pt, fill: col-amber.transparentize(30%)))
    #place(bottom + left, dx: 12pt, dy: -12pt, rect(width: 28pt, height: 1.5pt, fill: col-iris.transparentize(30%)))
    #place(bottom + left, dx: 12pt, dy: -12pt, rect(width: 1.5pt, height: 28pt, fill: col-iris.transparentize(30%)))
    #place(bottom + right, dx: -12pt, dy: -12pt, rect(width: 28pt, height: 1.5pt, fill: col-teal.transparentize(30%)))
    #place(bottom + right, dx: -12pt, dy: -12pt, rect(width: 1.5pt, height: 28pt, fill: col-teal.transparentize(30%)))

    // ---- Lingkaran besar pucat ----
    #place(top + right, dx: -70pt, dy: -70pt,
      circle(radius: 160pt, fill: col-navy.transparentize(96%)))
    #place(bottom + left, dx: 50pt, dy: 40pt,
      circle(radius: 180pt, fill: col-teal.transparentize(96%)))
    #place(top + left, dx: -40pt, dy: 280pt,
      circle(radius: 100pt, fill: col-amber.transparentize(97%)))
    #place(bottom + right, dx: -60pt, dy: -60pt,
      circle(radius: 100pt, fill: col-rose.transparentize(97%)))

    // ---- Lingkaran putus-putus ----
    #place(center + horizon, dx: 0pt, dy: 0pt,
      circle(radius: 260pt,
        stroke: (paint: col-navy.transparentize(94%), thickness: 0.8pt, dash: "dashed")))
    #place(center + horizon, dx: 0pt, dy: 0pt,
      circle(radius: 300pt,
        stroke: (paint: col-teal.transparentize(96%), thickness: 0.5pt, dash: (2pt, 8pt))))

    // ---- Watermark simbol matematika (PATCH 1: sqrt(2)) ----
    #place(top + right, dx: -50pt, dy: 90pt,
      text(size: 220pt, fill: col-navy.transparentize(97%), [$integral$]))
    #place(bottom + left, dx: 30pt, dy: -40pt,
      text(size: 200pt, fill: col-teal.transparentize(97%), [$sum$]))
    #place(top + left, dx: 30pt, dy: 350pt,
      text(size: 150pt, fill: col-rose.transparentize(97%), [$Delta$]))
    #place(bottom + right, dx: -40pt, dy: -180pt,
      text(size: 170pt, fill: col-iris.transparentize(97%), [$partial$]))
    #place(top + left, dx: 380pt, dy: -30pt,
      text(size: 130pt, fill: col-amber.transparentize(97%), [$arrow.r$]))
    #place(bottom + left, dx: 200pt, dy: -60pt,
      text(size: 160pt, fill: col-navy.transparentize(97%), [$infinity$]))
    #place(top + right, dx: -180pt, dy: 320pt,
      text(size: 140pt, fill: col-teal.transparentize(97%), [$sqrt(2)$]))
    #place(center + horizon, dx: 220pt, dy: -50pt,
      text(size: 120pt, fill: col-rose.transparentize(97%), [$approx$]))

    // ---- Titik-titik kecil tersebar ----
    #for (dx, dy, c) in (
      (60pt, 200pt, col-navy), (120pt, 420pt, col-teal), (40pt, 640pt, col-amber),
      (800pt, 180pt, col-rose), (760pt, 380pt, col-iris), (820pt, 600pt, col-teal),
      (150pt, 900pt, col-navy), (400pt, 980pt, col-rose), (650pt, 920pt, col-amber),
      (200pt, 1100pt, col-iris), (500pt, 30pt, col-teal), (700pt, 1150pt, col-navy),
    ) {
      place(top + left, dx: dx, dy: dy,
        circle(radius: 2.5pt, fill: c.transparentize(65%)))
    }

    // ---- Segitiga & persegi kecil dekoratif ----
    #place(top + right, dx: -120pt, dy: 200pt,
      polygon(fill: col-amber.transparentize(80%), (0pt, 0pt), (14pt, 0pt), (7pt, 12pt)))
    #place(bottom + left, dx: 80pt, dy: -220pt,
      polygon(fill: col-navy.transparentize(80%), (0pt, 0pt), (14pt, 0pt), (7pt, 12pt)))
    #place(top + left, dx: 300pt, dy: 20pt,
      rect(width: 8pt, height: 8pt, fill: col-rose.transparentize(70%), radius: 1pt))
    #place(bottom + right, dx: -200pt, dy: -20pt,
      rect(width: 8pt, height: 8pt, fill: col-teal.transparentize(70%), radius: 1pt))
    #place(top + left, dx: 420pt, dy: 1100pt,
      rect(width: 6pt, height: 6pt, fill: col-iris.transparentize(70%), radius: 50%))

    // ---- Band horizontal tipis ----
    #place(top + left, dx: 0pt, dy: 8mm,
      line(start: (0pt, 0pt), end: (841pt, 0pt),
        stroke: 0.5pt + col-navy.transparentize(92%)))
    #place(bottom + left, dx: 0pt, dy: -8mm,
      line(start: (0pt, 0pt), end: (841pt, 0pt),
        stroke: 0.5pt + col-teal.transparentize(92%)))

    // ---- Ruler marks di kiri & kanan ----
    #for j in range(1, 7) {
      place(top + left, dx: 2mm, dy: 100pt + j * 60pt,
        line(start: (0pt, 0pt), end: (8pt, 0pt), stroke: 0.6pt + ink-gray.transparentize(60%)))
      place(top + right, dx: -2mm - 8pt, dy: 100pt + j * 60pt,
        line(start: (0pt, 0pt), end: (8pt, 0pt), stroke: 0.6pt + ink-gray.transparentize(60%)))
    }

    // ---- Zigzag dekoratif ----
    #place(top + right, dx: -160pt, dy: -10pt,
      curve(
        stroke: 1.5pt + col-amber.transparentize(50%),
        curve.line((0pt, 12pt)),
        curve.line((12pt, 0pt)),
        curve.line((24pt, 12pt)),
        curve.line((36pt, 0pt)),
        curve.line((48pt, 12pt)),
      ))
    #place(bottom + left, dx: -10pt, dy: -160pt,
      curve(
        stroke: 1.5pt + col-navy.transparentize(50%),
        curve.line((12pt, 0pt)),
        curve.line((0pt, 12pt)),
        curve.line((12pt, 24pt)),
        curve.line((0pt, 36pt)),
        curve.line((12pt, 48pt)),
      ))

    // ---- Diagonal aksen ----
    #place(top + left, dx: 250pt, dy: 15pt,
      line(start: (0pt, 0pt), end: (35pt, -12pt), stroke: 1.5pt + col-amber))
    #place(top + right, dx: -250pt, dy: 15pt,
      line(start: (0pt, 0pt), end: (-35pt, -12pt), stroke: 1.5pt + col-navy))
    #place(bottom + left, dx: 250pt, dy: -15pt,
      line(start: (0pt, 0pt), end: (35pt, 12pt), stroke: 1.5pt + col-iris))
    #place(bottom + right, dx: -250pt, dy: -15pt,
      line(start: (0pt, 0pt), end: (-35pt, 12pt), stroke: 1.5pt + col-teal))
    #place(top + left, dx: 60pt, dy: 500pt,
      line(start: (0pt, 0pt), end: (18pt, 18pt), stroke: 1pt + col-rose.transparentize(40%)))
    #place(bottom + right, dx: -80pt, dy: 500pt,
      line(start: (0pt, 0pt), end: (-18pt, -18pt), stroke: 1pt + col-teal.transparentize(40%)))
  ],
)

#set text(
  font: ("Google Sans", "DejaVu Sans", "Liberation Sans"),
  fill: ink-dark,
  size: 9.2pt,
  lang: "id",
)
#set par(leading: 0.42em, spacing: 0.5em, justify: true)
#show math.equation: set text(
  font: ("Latin Modern Math", "DejaVu Math TeX Gyre"),
  size: 9.6pt,
  fill: rgb("#121826"),
)

// =============================================================================
// LOGO — PATCH 2: fit contain dalam box 32pt
// =============================================================================
#let logo-items = (
  (path: "img/logo_dikti.png",    w: 110pt),
  (path: "img/logo_vokasi.png",   w: 95pt),
  (path: "img/logo_pens.png",     w: 34pt),
  (path: "img/logo_blu.png",      w: 32pt),
  (path: "img/logo_inovasi.png",  w: 40pt),
)

#let logo-bar(gap: 8pt, pad-x: 10pt, pad-y: 5pt) = {
  let rendered = logo-items.map(item => {
    box(
      width: item.w,
      height: 32pt,
      align(center + horizon, image(
        item.path,
        width: item.w,
        height: 32pt,
        fit: "contain",
      ))
    )
  })
  box(
    fill: bg-logo,
    stroke: 1pt + line-muted,
    radius: 6.5pt,
    inset: (x: pad-x, y: pad-y),
    stack(dir: ltr, spacing: gap, ..rendered),
  )
}

// =============================================================================
// KOMPONEN
// =============================================================================
#let tag-pill(label, fill-c: col-navy, text-c: white) = box(
  fill: fill-c,
  radius: 4pt,
  inset: (x: 7pt, y: 3.2pt),
  text(size: 7.4pt, weight: "bold", fill: text-c, tracking: 0.3pt, upper(label)),
)

#let kti-card(code, heading, accent: col-navy, body) = block(
  width: 100%,
  fill: bg-card,
  stroke: (left: 3.2pt + accent, top: 0.9pt + line-muted, right: 0.9pt + line-muted, bottom: 0.9pt + line-muted),
  radius: 6.5pt,
  inset: (x: 9pt, y: 7.5pt),
  breakable: false,
)[
  #place(top + right, dx: -3pt, dy: 3pt,
    polygon(fill: accent.transparentize(85%), (0pt, 0pt), (18pt, 0pt), (18pt, 4pt), (4pt, 4pt)))
  #grid(
    columns: (auto, auto, 1fr, auto),
    gutter: 5.5pt,
    align: (left + horizon, left + horizon, left + horizon, right + horizon),
    box(width: 6pt, height: 6pt, radius: 50%, fill: accent),
    box(
      fill: accent.transparentize(90%),
      stroke: 0.95pt + accent,
      radius: 3.5pt,
      inset: (x: 4.5pt, y: 1.8pt),
      text(size: 7.8pt, weight: "bold", fill: accent, code),
    ),
    text(size: 10pt, weight: "bold", fill: ink-dark, heading),
    text(size: 8.5pt, fill: accent.transparentize(25%), weight: "bold", [◆]),
  )
  #v(3pt)
  #grid(
    columns: (auto, 1fr, auto, auto),
    gutter: 3.5pt,
    align: horizon,
    box(width: 3.5pt, height: 3.5pt, radius: 50%, fill: accent.transparentize(30%)),
    line(length: 100%, stroke: 0.6pt + line-muted),
    box(width: 3.5pt, height: 3.5pt, radius: 50%, fill: accent.transparentize(30%)),
    text(size: 7pt, fill: accent.transparentize(40%), [◆]),
  )
  #v(4.5pt)
  #body
]

// PATCH 4: quote lebih kecil & lebih pudar
#let note-box(accent: col-teal, body) = block(
  width: 100%,
  fill: bg-soft,
  stroke: (left: 2.4pt + accent, rest: 0.65pt + line-muted),
  radius: 4.5pt,
  inset: (x: 8pt, y: 5.5pt),
)[
  #place(top + right, dx: -4pt, dy: 2pt,
    text(size: 8pt, fill: accent.transparentize(75%), [❞]))
  #body
]

// PATCH 5: dot bottom-right (simetris dengan top-right circle)
#let metric-card(num-val, unit-val, caption, accent: col-teal) = block(
  width: 100%,
  fill: bg-card,
  stroke: (top: 2.5pt + accent, rest: 0.85pt + line-muted),
  radius: 5.5pt,
  inset: (x: 7pt, y: 6pt),
)[
  #place(top + right, dx: -6pt, dy: 6pt, circle(radius: 3.5pt, fill: accent.transparentize(65%)))
  #place(bottom + right, dx: -6pt, dy: -5pt, circle(radius: 2.5pt, fill: accent.transparentize(55%)))
  #text(size: 6.2pt, weight: "bold", fill: ink-gray, tracking: 0.35pt, upper(caption))
  #v(1pt)
  #text(size: 13pt, weight: "bold", fill: accent, num-val)
  #h(2pt)
  #text(size: 7.5pt, weight: "semibold", fill: ink-dark, unit-val)
]

// --- Alur Metodologi ---
#let alur-riset-kti() = {
  let langkah = (
    ("1. Gap & Model", "F(x) = 15x + 6x²", col-rose),
    ("2. Diskritisasi", "Pias Riemann n → ∞", col-iris),
    ("3. Evaluasi TDK", "Antiturunan [0, 2 m]", col-navy),
    ("4. Validasi", "ΔEk & Uji Galat %", col-teal),
  )
  grid(
    columns: (1fr, 1fr, 1fr, 1fr),
    gutter: 4.5pt,
    ..langkah.map(((top-lbl, sub-lbl, c)) => {
      block(
        width: 100%,
        fill: bg-soft,
        stroke: (top: 2.2pt + c, rest: 0.6pt + line-muted),
        radius: 4.5pt,
        inset: (x: 5pt, y: 5pt),
      )[
        #text(size: 7pt, weight: "bold", fill: c, top-lbl)
        #linebreak()
        #text(size: 6.8pt, fill: ink-dark, sub-lbl)
      ]
    }),
  )
}

// =============================================================================
// PEGAS — layout() untuk baca lebar kolom aktual
// =============================================================================
#let spring-drawing(sh: 26pt, coils: 14) = layout(size => {
  let sw = size.width
  let n = coils
  let step = sw / n
  let mid = sh / 2
  let amp = mid - 2.5pt
  let zigzag = range(1, n).map(i => {
    let y-val = if calc.odd(i) { mid - amp } else { mid + amp }
    (i * step, y-val)
  })
  let pts = ((0pt, mid),) + zigzag + ((sw, mid),)
  box(width: sw, height: sh, curve(
    stroke: 2pt + col-amber,
    curve.move(pts.at(0)),
    ..pts.slice(1).map(p => curve.line(p)),
  ))
})

#let skematik-sistem() = block(
  width: 100%,
  fill: bg-soft,
  stroke: 0.7pt + line-muted,
  radius: 5pt,
  inset: (x: 7pt, y: 5pt),
)[
  #grid(
    columns: (10pt, 1fr, auto, auto),
    align: horizon,
    gutter: 3.5pt,
    stack(
      dir: ttb,
      spacing: 1pt,
      rect(width: 8pt, height: 26pt, fill: ink-gray, radius: 2pt),
      text(size: 5.5pt, fill: ink-gray, [wall]),
    ),
    spring-drawing(sh: 26pt, coils: 14),
    stack(
      dir: ttb,
      spacing: 2pt,
      box(
        width: 38pt,
        height: 26pt,
        fill: bg-card,
        stroke: 1.2pt + col-navy,
        radius: 4pt,
        align(center + horizon, text(size: 8pt, weight: "bold", fill: ink-dark, [$m = 4 "kg"$])),
      ),
      text(size: 5.5pt, fill: ink-gray, [beban]),
    ),
    stack(
      dir: ttb,
      spacing: 1.2pt,
      text(size: 7pt, weight: "bold", fill: col-rose, [$F(x) = 15x + 6x^2 "N"$]),
      grid(
        columns: (38pt, auto),
        align: horizon,
        line(length: 38pt, stroke: 2pt + col-rose),
        polygon(fill: col-rose, (0pt, 0pt), (6pt, 3.2pt), (0pt, 6.4pt)),
      ),
      text(size: 6.6pt, fill: col-amber, weight: "semibold", [$x: 0 arrow.r 2.0 "m"$]),
    ),
  )
]

// =============================================================================
// PLOT RIEMANN
// =============================================================================
#let plot-riemann-kti() = {
  let w = 300pt
  let h = 155pt
  let pad-l = 28pt
  let pad-r = 11pt
  let pad-t = 13pt
  let pad-b = 19pt
  let plot-w = w - pad-l - pad-r
  let plot-h = h - pad-t - pad-b

  let f(x) = 15.0 * x + 6.0 * x * x
  let x-max = 2.15
  let y-max = 60.0
  let sx(x) = pad-l + (x / x-max) * plot-w
  let sy(y) = h - pad-b - (y / y-max) * plot-h

  box(width: w, height: h, fill: bg-soft, stroke: 0.7pt + line-muted, radius: 5.5pt)[
    #for yv in (15, 30, 45, 54) {
      place(top + left, line(
        start: (pad-l, sy(yv)), end: (w - pad-r, sy(yv)),
        stroke: (paint: line-muted, thickness: 0.65pt, dash: "dashed"),
      ))
      place(top + left, dx: 3.5pt, dy: sy(yv) - 4pt,
        text(size: 6.5pt, fill: ink-gray, str(yv)))
    }
    #let n = 10
    #let dx-step = 2.0 / n
    #for i in range(n) {
      let x0 = i * dx-step
      let x1 = (i + 1) * dx-step
      let xm = (x0 + x1) / 2.0
      let fv = f(xm)
      place(top + left, dx: sx(x0), dy: sy(fv),
        rect(
          width: sx(x1) - sx(x0),
          height: sy(0) - sy(fv),
          fill: col-teal.transparentize(66%),
          stroke: 0.65pt + col-teal,
        ))
    }
    #let pts = range(41).map(i => {
      let xv = (i / 40.0) * 2.0
      (sx(xv), sy(f(xv)))
    })
    #place(top + left, curve(
      stroke: 2pt + col-rose,
      curve.move(pts.at(0)),
      ..pts.slice(1).map(p => curve.line(p)),
    ))
    #place(top + left, line(
      start: (sx(2.0), sy(0)), end: (sx(2.0), sy(54)),
      stroke: (paint: col-amber, thickness: 1pt, dash: "dotted"),
    ))
    #place(top + left, dx: sx(2.0) - 3.2pt, dy: sy(54) - 3.2pt,
      circle(radius: 3.2pt, fill: col-amber, stroke: 0.8pt + bg-card))
    #place(top + left, dx: sx(2.0) - 62pt, dy: sy(54) + 6pt,
      box(
        fill: bg-card, stroke: 0.65pt + col-amber, radius: 2.5pt,
        inset: (x: 4pt, y: 1.2pt),
        text(size: 6.4pt, fill: col-amber, weight: "bold", "(2.0 m, 54 N)"),
      ))
    #place(top + left, line(start: (pad-l, sy(0)), end: (w - pad-r + 3pt, sy(0)), stroke: 1pt + ink-gray))
    #place(top + left, line(start: (pad-l, sy(0)), end: (pad-l, pad-t - 3pt), stroke: 1pt + ink-gray))
    #place(top + left, dx: pad-l + 3pt, dy: 2pt,
      text(size: 6.8pt, fill: col-rose, weight: "bold", [F(x) [N]]))
    #place(top + left, dx: w - 26pt, dy: sy(0) + 3.5pt,
      text(size: 6.8pt, fill: col-navy, weight: "bold", [x [m]]))
    #for xv in ("0.5", "1.0", "1.5", "2.0") {
      let num = float(xv)
      place(top + left, dx: sx(num) - 5.5pt, dy: sy(0) + 3.5pt,
        text(size: 6.5pt, fill: ink-gray, xv))
    }
    #place(top + left, dx: sx(0.8), dy: sy(15.0),
      box(
        fill: bg-card.transparentize(6%),
        stroke: 0.7pt + col-teal, radius: 3pt,
        inset: (x: 4.5pt, y: 1.8pt),
        text(size: 7.2pt, fill: col-teal, weight: "bold",
          [$W = integral_0^2 F(x) dif x = 46.0 "J"$]),
      ))
  ]
}

// =============================================================================
// GRAFIK BATANG
// =============================================================================
#let grafik-komparasi() = {
  let rows = (
    (name: "Gaya Konstan Maksimum (54 N × 2.0 m)", w-val: 108.0, err-lbl: "+134.8%", clr: col-rose),
    (name: "Hampiran Linear / Trapesium", w-val: 54.0, err-lbl: "+17.4%", clr: col-iris),
    (name: "Integral Tentu Eksak (TDK II)", w-val: 46.0, err-lbl: "0.0% (Acuan)", clr: col-teal),
  )
  let peak = 115.0
  stack(
    dir: ttb,
    spacing: 4pt,
    ..rows.map(r => {
      let pct = (r.w-val / peak) * 100%
      block(
        width: 100%,
        fill: bg-soft,
        stroke: 0.6pt + line-muted,
        radius: 4pt,
        inset: (x: 5.5pt, y: 4pt),
      )[
        #grid(
          columns: (1fr, auto),
          text(size: 7.2pt, fill: ink-dark, weight: "semibold", r.name),
          text(size: 7.2pt, fill: r.clr, weight: "bold", [#r.w-val J (#r.err-lbl)]),
        )
        #v(2pt)
        #box(width: 100%, height: 6pt, fill: line-muted.transparentize(45%), radius: 3pt)[
          #box(width: pct, height: 6pt, fill: r.clr, radius: 3pt)
        ]
      ]
    }),
  )
}

#let mini-panel(title, accent, items) = block(
  width: 100%,
  fill: bg-soft,
  stroke: (top: 2pt + accent, rest: 0.55pt + line-muted),
  radius: 4.5pt,
  inset: (x: 6.5pt, y: 5pt),
)[
  #text(size: 7.4pt, weight: "bold", fill: accent, title)
  #v(3pt)
  #items.map(it => text(size: 6.9pt, fill: ink-dark, [• #it])).join(linebreak())
]

// =============================================================================
// HEADER — PATCH 3: tag-pill stack vertikal
// =============================================================================
#block(
  width: 100%,
  fill: bg-card,
  stroke: (top: 4pt + col-navy, rest: 0.85pt + line-muted),
  radius: 8.5pt,
  inset: 13pt,
)[
  #grid(
    columns: (1fr, auto),
    gutter: 10pt,
    align: horizon,
    stack(
      dir: ttb,
      spacing: 4pt,
      tag-pill("KARYA TULIS ILMIAH • PROYEK AKHIR MATEMATIKA 1", fill-c: col-navy, text-c: white),
      tag-pill("KALKULUS INTEGRAL & MEKANIKA", fill-c: col-teal, text-c: white),
    ),
    logo-bar(gap: 8pt, pad-x: 10pt, pad-y: 5pt),
  )
  #v(6pt)
  #grid(
    columns: (1fr, auto),
    gutter: 12pt,
    align: horizon,
    [
      #text(size: 18pt, weight: "bold", fill: ink-dark,
        [Pemodelan Matematis Usaha Mekanik pada Gaya Berubah Berbasis Integral Tentu])
      #v(2.5pt)
      #text(size: 8.6pt, fill: ink-gray,
        [Dari limit jumlah Riemann sampai Teorema Dasar Kalkulus II — plus komparasi galat biar nggak salah desain aktuator])
    ],
    block(
      fill: bg-soft,
      stroke: 0.85pt + col-amber,
      radius: 5.5pt,
      inset: (x: 9pt, y: 6.5pt),
      width: 140pt,
    )[
      #text(size: 6.2pt, weight: "bold", fill: col-amber, tracking: 0.35pt,
        upper("Penulis & Afiliasi"))
      #v(1.5pt)
      #text(size: 9.5pt, weight: "bold", fill: ink-dark, "Arya Aditya Adiaksa")
      #v(2pt)
      #line(length: 100%, stroke: 0.55pt + line-muted)
      #v(2.5pt)
      #text(size: 7.5pt, weight: "bold", fill: col-navy, "NRP: 2126600032")
      #linebreak()
      #text(size: 7.3pt, fill: ink-dark, "Kelas: 1 D4 Eb")
      #linebreak()
      #text(size: 7.2pt, weight: "semibold", fill: col-iris, "STr Teknik Elektronika • PENS")
    ],
  )
  #v(6.5pt)
  #grid(
    columns: (1fr, 1fr, 1fr, 1fr, 1fr),
    gutter: 1.5pt,
    rect(height: 3.5pt, fill: col-navy, radius: 1.5pt),
    rect(height: 3.5pt, fill: col-teal, radius: 1.5pt),
    rect(height: 3.5pt, fill: col-rose, radius: 1.5pt),
    rect(height: 3.5pt, fill: col-amber, radius: 1.5pt),
    rect(height: 3.5pt, fill: col-iris, radius: 1.5pt),
  )
]

#v(5.5pt)

// =============================================================================
// KPI
// =============================================================================
#grid(
  columns: (1fr, 1fr, 1fr, 1fr),
  gutter: 6pt,
  metric-card("46.0", "Joule", "Usaha Eksak [0, 2 m]", accent: col-teal),
  metric-card("0 → 54", "Newton", "Gaya F(x) = 15x + 6x²", accent: col-rose),
  metric-card("4.80", "m/s", "Kecepatan Akhir (m = 4 kg)", accent: col-navy),
  metric-card("+134.8%", "Galat", "Overestimate Gaya Tetap", accent: col-amber),
)

#v(5.5pt)

// =============================================================================
// STRUKTUR 2 KOLOM
// =============================================================================
#grid(
  columns: (1.02fr, 0.98fr),
  gutter: 7pt,
  align: top,

  // --- KOLOM KIRI ---
  stack(
    dir: ttb,
    spacing: 7pt,

    kti-card("01", "Kenapa Sih Penting? Latar Belakang & Tujuan", accent: col-amber)[
      *Intinya begini:* rumus usaha yang sering kita pakai, $W = F dot Delta x$, itu cuma valid kalau gayanya **konstan**. Begitu gaya berubah terhadap posisi $F(x)$ — kayak di pegas progresif atau aktuator — rumus itu langsung meleset. Kalau dipakai mentah-mentah, desain aktuator bisa kelebihan spesifikasi (_over-specification_) dan boros daya.

      #v(3pt)
      *Yang mau kita cari:* formulasi integral tentu buat usaha mekanik, kaitannya dengan perubahan energi kinetik, dan seberapa besar selisihnya kalau kita pakai asumsi gaya tetap pada selang $x in [0, 2.0] "m"$.

      #v(3.5pt)
      #grid(
        columns: (1fr, 1fr),
        gutter: 5.5pt,
        block(fill: bg-soft, stroke: 0.6pt + line-muted, radius: 4pt, inset: 5.5pt)[
          #text(size: 7pt, weight: "bold", fill: ink-gray, "Model Konstan")
          #v(1pt)
          $ W = F dot Delta x $
          #v(1pt)
          #text(size: 6.8pt, fill: col-rose, [Nggak akurat kalau $F$ berubah.])
        ],
        block(fill: bg-soft, stroke: 0.85pt + col-teal, radius: 4pt, inset: 5.5pt)[
          #text(size: 7pt, weight: "bold", fill: col-teal, "Model Integral Tentu")
          #v(1pt)
          $ W = integral_a^b F(x) dif x quad ["J"] $
          #v(1pt)
          #text(size: 6.8pt, fill: ink-dark, [Eksak buat gaya bergantung $x$.])
        ],
      )
    ],

    kti-card("02", "Teori Singkat: Dari Newton ke Integral", accent: col-iris)[
      Coba kita telusuri. Setiap perpindahan kecil $dif x$ menyumbang usaha $dif W = F(x) dif x$. Kalau digabung lewat aturan rantai Hukum II Newton ($F = m (dif v)/(dif t) = m v (dif v)/(dif x)$), usaha total yang dihasilkan ternyata **sama persis** dengan perubahan energi kinetik ($Delta E_k$):

      #v(3pt)
      #note-box(accent: col-iris)[
        $
          W &= integral_a^b F(x) dif x = integral_(v_a)^(v_b) m v dif v = lr([ 1/2 m v^2 ])_(v_a)^(v_b) = 1/2 m v_b^2 - 1/2 m v_a^2 = Delta E_k
        $
      ]
      #v(3.5pt)
      #alur-riset-kti()
    ],

    kti-card("03", "Cara Hitung: Model & Evaluasi Analitik", accent: col-rose)[
      Sistem uji yang kita pakai: beban $m = 4 "kg"$ di lintasan $[0, 2.0] "m"$, dengan gaya progresif $F(x) = 15x + 6x^2 "N"$. Artinya, kekakuan sesaat $k_"eff"(x) = (dif F)/(dif x) = 15 + 12x$ naik dari $15$ ke $39 "N/m"$ — makin jauh posisinya, makin besar gaya yang dibutuhkan.

      #v(3pt)
      #skematik-sistem()
      #v(3.5pt)

      #note-box(accent: col-amber)[
        $
          W &= integral_0^2 (15x + 6x^2) dif x = lr([ 15/2 x^2 + 2x^3 ])_0^2 \
          &= (7.5(4) + 2(8)) - 0 = 30.0 "J" + 16.0 "J" = bold(46.0 "Joule")
        $
      ]
      #v(2.5pt)
      #text(size: 7.5pt, fill: ink-gray)[
        Satuan SI: $1 "J" = 1 "N" dot "m" = 1 "kg" dot "m"^2 slash "s"^2$. Kontribusi linear: $30.0 "J"$; non-linear: $16.0 "J"$.
      ]
    ],

    kti-card("07", "Kamus Simbol Cepat", accent: col-navy)[
      #table(
        columns: (0.7fr, 1.6fr, 0.7fr),
        align: (center + horizon, left + horizon, center + horizon),
        fill: (x, y) => if y == 0 { bg-soft } else if calc.odd(y) { bg-card } else { bg-soft.transparentize(50%) },
        stroke: 0.5pt + line-muted,
        inset: (x: 4pt, y: 3pt),
        text(size: 7.3pt, weight: "bold", fill: col-navy, [Simbol]),
        text(size: 7.3pt, weight: "bold", fill: col-navy, [Besaran]),
        text(size: 7.3pt, weight: "bold", fill: col-navy, [Satuan]),
        [$W$], [Usaha mekanik], [J],
        [$F(x)$], [Gaya fungsi posisi], [N],
        [$x$], [Perpindahan], [m],
        [$m$], [Massa beban], [kg],
        [$v$], [Kecepatan], [m/s],
        [$k_"eff"$], [Kekakuan efektif], [N/m],
        [$Delta E_k$], [Perubahan energi kinetik], [J],
        [$n$], [Jumlah pias Riemann], [—],
      )
    ],
  ),

  // --- KOLOM KANAN ---
  stack(
    dir: ttb,
    spacing: 7pt,

    kti-card("04", "Pias Riemann: Hitung Lewat Luas", accent: col-navy)[
      Gagasan di balik integral tentu sebenarnya simpel. Selang $[0, 2.0]$ kita potong jadi $n$ pias kecil selebar $Delta x = 2.0 / n$, lalu di tiap pias kita ambil satu titik sampel $x_i^*$. Jumlah luas persegi panjang inilah yang jadi pendekatan usaha. Pas $n -> infinity$, jumlahnya konvergen ke luas daerah di bawah kurva $F(x)$:

      #v(2pt)
      $ W = lim_(n -> infinity) sum_(i=1)^n F(x_i^*) Delta x = integral_0^2 (15x + 6x^2) dif x $
      #v(3pt)
      #align(center, plot-riemann-kti())
      #v(2.5pt)
      #text(size: 7.2pt, fill: ink-gray)[
        *Gambar 1.* Ilustrasi $n = 10$ pias Riemann mendekati luas daerah di bawah kurva $F(x) = 15x + 6x^2$.
      ]
    ],

    kti-card("05", "Hasil Angka & Kinematika Benda", accent: col-teal)[
      #table(
        columns: (0.85fr, 1fr, 1.15fr, 1.1fr),
        align: center + horizon,
        fill: (x, y) => if y == 0 { bg-soft } else if y == 5 { col-teal.transparentize(85%) } else if calc.odd(y) { bg-card } else { bg-soft.transparentize(50%) },
        stroke: 0.55pt + line-muted,
        inset: (x: 4pt, y: 3.5pt),
        text(size: 7.5pt, weight: "bold", fill: col-navy, [$x$ [m]]),
        text(size: 7.5pt, weight: "bold", fill: col-rose, [$F(x)$ [N]]),
        text(size: 7.5pt, weight: "bold", fill: col-iris, [$k_"eff"(x)$ [N/m]]),
        text(size: 7.5pt, weight: "bold", fill: col-teal, [$W(x)$ [J]]),
        [0.00], [0.00], [15.0], [0.00],
        [0.50], [9.00], [21.0], [2.13],
        [1.00], [21.00], [27.0], [9.50],
        [1.50], [36.00], [33.0], [23.63],
        [*2.00*], [*54.00*], [*39.0*], [*46.00*],
      )
      #v(3pt)
      #text(size: 7.8pt, fill: ink-dark)[
        Kalau kita hitung untuk kondisi awal diam ($v_0 = 0$) di lintasan tanpa gesekan, kecepatan akhirnya langsung ketemu dari prinsip energi kinetik:
        $ v = sqrt((2 W)/m) = sqrt((2 times 46.0)/4) = sqrt(23) approx bold(4.80 "m/s") $
      ]
    ],

    kti-card("06", "Bandingkan & Simpulkan", accent: col-teal)[
      Pertanyaannya: seberapa besar selisih antara asumsi gaya tetap vs integral tentu? Ternyata kalau kita pakai gaya konstan maksimum ($54 "N" times 2.0 "m" = 108.0 "J"$), hasilnya kelebihan *$62.0 "J"$* atau sekitar *$+134.8\%$* dibanding nilai eksaknya:

      #v(2.5pt)
      #grafik-komparasi()
      #v(4pt)
      #note-box(accent: col-teal)[
        *Kesimpulannya:* integral tentu ngasih nilai usaha eksak *$46.0 "Joule"$* ($v = 4.80 "m/s"$). Jadi, desain aktuator bisa lebih presisi dan nggak kena _over-specification_ daya gara-gara asumsi gaya konstan.
      ]
    ],
  ),
)

#v(5.5pt)

// =============================================================================
// CARD 08 FULL-WIDTH
// =============================================================================
#kti-card("08", "Cek Validasi, Aplikasi Nyata & Ide Lanjutan", accent: col-iris)[
  #grid(
    columns: (1fr, 1fr, 1fr),
    gutter: 8pt,
    mini-panel("Aplikasi Praktis", col-teal, (
      [Desain pegas progresif otomotif dengan profil gaya non-linear],
      [Kalibrasi aktuator servo untuk lintasan presisi],
      [Perhitungan daya motor konveyor variabel],
    )),
    mini-panel("Validasi Numerik", col-navy, (
      [Trapesium ($n = 10$): $54.0 "J"$, galat $+17.4\%$],
      [Simpson $1 slash 3$ ($n = 10$): $46.0 "J"$, galat $0.0\%$],
      [Riemann titik tengah konvergen ke $46.0 "J"$],
    )),
    mini-panel("Ide Lanjutan", col-amber, (
      [Integrasi redaman viskos $F_d = -c v$ (ODE orde 2)],
      [Analisis usaha vektor multi-sumbu (3D)],
      [Validasi eksperimen via load cell & encoder],
    )),
  )
  #v(7pt)
  #grid(
    columns: (auto, 1fr, auto),
    gutter: 4pt,
    align: horizon,
    box(width: 4pt, height: 4pt, radius: 50%, fill: col-iris.transparentize(30%)),
    line(length: 100%, stroke: 0.6pt + line-muted),
    box(width: 4pt, height: 4pt, radius: 50%, fill: col-iris.transparentize(30%)),
  )
  #v(6pt)
  #grid(
    columns: (1fr, 1fr, 1fr, 1fr),
    gutter: 7pt,
    align: horizon,
    [
      #text(size: 6.4pt, weight: "bold", fill: ink-gray, tracking: 0.3pt, upper("Total Usaha"))
      #linebreak()
      #text(size: 13pt, weight: "bold", fill: col-teal, [46.0 J])
    ],
    [
      #text(size: 6.4pt, weight: "bold", fill: ink-gray, tracking: 0.3pt, upper("Kontribusi Linear"))
      #linebreak()
      #text(size: 13pt, weight: "bold", fill: col-navy, [30.0 J])
    ],
    [
      #text(size: 6.4pt, weight: "bold", fill: ink-gray, tracking: 0.3pt, upper("Kontribusi Non-linear"))
      #linebreak()
      #text(size: 13pt, weight: "bold", fill: col-rose, [16.0 J])
    ],
    [
      #text(size: 6.4pt, weight: "bold", fill: ink-gray, tracking: 0.3pt, upper("Kelebihan Gaya Tetap"))
      #linebreak()
      #text(size: 13pt, weight: "bold", fill: col-amber, [+62.0 J])
    ],
  )
]

#v(5.5pt)

// =============================================================================
// FOOTER
// =============================================================================
#block(
  width: 100%,
  fill: bg-card,
  stroke: (left: 3.5pt + col-navy, rest: 0.85pt + line-muted),
  radius: 5.5pt,
  inset: (x: 9pt, y: 4.5pt),
)[
  #grid(
    columns: (1fr, auto, auto),
    gutter: 8pt,
    align: horizon,
    text(size: 7.2pt, fill: ink-gray)[
      *Pustaka:* Stewart, J. (2015). _Calculus: Early Transcendentals_ (8th ed.). Cengage. • Halliday, D., Resnick, R., & Walker, J. (2018). _Fundamentals of Physics_ (11th ed.). Wiley.
    ],
    stack(
      dir: ltr,
      spacing: 3pt,
      box(width: 4pt, height: 4pt, radius: 50%, fill: col-navy),
      box(width: 4pt, height: 4pt, radius: 50%, fill: col-teal),
      box(width: 4pt, height: 4pt, radius: 50%, fill: col-amber),
    ),
    text(size: 7.2pt, weight: "bold", fill: col-navy)[
      STr Teknik Elektronika • PENS • 2026
    ],
  )
]
