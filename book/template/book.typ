// Layout for the PDF book. Heading levels: 1 = part (ค่าย), 2 = lesson, 3 = section.
// Lesson files are shared with the website, so all styling lives here.

#let accent = rgb("#1769aa")
#let ink = rgb("#1f2d3a")
#let muted = rgb("#607080")
#let rule = rgb("#dce3ea")
#let tint = rgb("#f4f7fa")

#let body-font = ("Sarabun", "Noto Sans Thai")
#let heading-font = ("IBM Plex Sans Thai", "Sarabun")
#let code-font = ("Zenbones Brainy", "DejaVu Sans Mono", "Sarabun")

// Own counters rather than heading numbering: lesson numbers run on across parts.
// Each is stepped while its heading is shown, so at the heading's location it is one behind.
#let parts = counter("parts")
#let lessons = counter("lessons")
#let sections = counter("sections")
#let lesson-number(loc) = str(lessons.at(loc).first() + 1)

#let cover(title, subtitle, author, url) = page(fill: rgb("#253241"), margin: 2.6cm, header: none, footer: none, {
  set text(fill: white, font: heading-font)
  v(1fr)
  rect(width: 3.2cm, height: 4pt, fill: rgb("#61dafb"))
  v(0.8cm)
  { set par(leading: 0em); set text(34pt, weight: "bold", top-edge: "ascender", bottom-edge: "descender"); title }
  v(0.5cm)
  text(17pt, fill: rgb("#cdd7e1"), subtitle)
  v(1fr)
  text(14pt, weight: "medium", author)
  linebreak()
  link(url, text(10pt, fill: rgb("#61dafb"), url.replace("https://", "").trim("/")))
})

#let contents() = {
  heading(level: 2, outlined: false, bookmarked: true)[สารบัญ]
  show outline.entry.where(level: 1): it => {
    v(1.1em, weak: true)
    link(it.element.location(), text(font: heading-font, weight: "bold", fill: accent, it.element.body))
  }
  show outline.entry.where(level: 2): it => link(it.element.location(), block(above: 0.72em, {
    box(width: 2em, text(fill: muted, context lesson-number(it.element.location())))
    it.element.body
    box(width: 1fr, inset: (x: 0.5em), repeat(gap: 0.35em, text(fill: rule, ".")))
    it.page()
  }))
  outline(title: none, depth: 2)
}

// Full-page opener listing the lessons in the part.
#let part-page(it) = {
  pagebreak(weak: true)
  parts.step()
  let next = query(selector(heading.where(level: 1)).after(it.location(), inclusive: false))
  let inside = selector(heading.where(level: 2)).after(it.location())
  if next.len() > 0 { inside = inside.before(next.first().location()) }
  v(4.5cm)
  text(12pt, font: heading-font, weight: "medium", fill: accent)[ส่วนที่ #context parts.display()]
  v(0.3cm, weak: true)
  block(text(30pt, font: heading-font, weight: "bold", fill: ink, it.body))
  v(0.6cm)
  line(length: 3.2cm, stroke: 3pt + accent)
  v(0.7cm)
  for lesson in query(inside) {
    link(lesson.location(), block(above: 0.85em, {
      box(width: 2.2em, text(fill: accent, weight: "bold", lesson-number(lesson.location())))
      text(weight: "regular", fill: ink, lesson.body)
      h(1fr)
      text(weight: "regular", fill: muted, str(counter(page).at(lesson.location()).first()))
    }))
  }
}

#let lesson-title(it) = {
  pagebreak(weak: true)
  if it.outlined {
    lessons.step()
    sections.update(0)
    text(11pt, font: heading-font, weight: "medium", fill: accent)[บทที่ #context lessons.display()]
    v(0.35cm, weak: true)
  }
  block(below: 0.9cm, width: 100%, stroke: (bottom: 1.2pt + accent), inset: (bottom: 0.35cm),
    text(23pt, font: heading-font, weight: "bold", fill: ink, it.body))
}

#let running-header() = context {
  let here-page = here().page()
  let openers = query(selector(heading.where(level: 1)).or(heading.where(level: 2)))
  // Openers already show their title in the page body.
  if openers.any(h => h.location().page() == here-page) { return }
  let before = openers.filter(h => h.location().page() < here-page)
  if before.len() == 0 { return }
  set text(9pt, font: heading-font, fill: muted)
  block(width: 100%, stroke: (bottom: 0.5pt + rule), inset: (bottom: 5pt), {
    let above = before.filter(h => h.level == 1)
    if above.len() > 0 { above.last().body }
    h(1fr)
    before.last().body
  })
}

#let book(title: "", subtitle: "", author: "", url: "", body) = {
  set document(title: title, author: author)
  set text(10.5pt, lang: "th", font: body-font, fill: ink)
  set par(leading: 0.8em, spacing: 1.15em, linebreaks: "optimized")
  set page(
    paper: "a4",
    margin: (x: 2.4cm, top: 2.3cm, bottom: 2cm),
    header: running-header(),
    footer: context align(center, text(9pt, font: heading-font, fill: muted, counter(page).display())),
  )

  show heading.where(level: 1): part-page
  show heading.where(level: 2): lesson-title
  show heading.where(level: 3): set block(above: 2em, below: 1.15em)
  show heading.where(level: 4): set block(above: 1.7em, below: 1em)
  show heading.where(level: 3): it => block({
    sections.step()
    set text(14.5pt, font: heading-font, weight: "bold", fill: ink)
    text(fill: accent, context [#lessons.display().#sections.display()])
    h(0.55em)
    it.body
  })
  show heading.where(level: 4): it => block(
    text(11.5pt, font: heading-font, weight: "semibold", fill: accent, it.body))

  // Thai line breaking may otherwise start a line with ")" or "ๆ".
  show regex("[\u{0e00}-\u{0e7f}]\)"): it => it.text.first() + sym.wj + ")"
  show regex("(เรื่อย|ง่าย|ต่าง|อื่น|ตรง|เล็ก|นาน|บ่อย|แคบ|ซ้ำ|จริง|ใหม่|ใหญ่|ใด|ต้น|ต่อ|สั้น|กลาง|ใกล้) ๆ"): box

  show link: set text(fill: accent)
  set list(indent: 0.4em, body-indent: 0.6em, spacing: 0.85em, marker: text(fill: accent, "•"))
  set enum(indent: 0.4em, body-indent: 0.6em, spacing: 0.85em)

  show raw: set text(font: code-font, size: 9.2pt)
  show raw.where(block: false): box.with(fill: tint, inset: (x: 3pt), outset: (y: 3pt), radius: 2pt)
  show raw.where(block: true): it => block(
    breakable: it.text.split("\n").len() > 20,  // keep short snippets on one page
    width: 100%, fill: tint, stroke: (left: 2.5pt + accent), inset: (x: 11pt, y: 10pt),
    above: 1.2em, below: 1.3em, { set par(leading: 0.62em, linebreaks: "simple"); it },
  )

  set table(
    inset: (x: 9pt, y: 7pt),
    align: left + horizon,
    fill: (_, y) => if y == 0 { tint },
    stroke: (_, y) => (bottom: if y == 0 { 1pt + accent } else { 0.5pt + rule }),
  )
  show table.cell.where(y: 0): set text(font: heading-font, weight: "semibold")
  show table: set block(above: 1.3em, below: 1.4em, breakable: false)
  show table: set par(leading: 0.65em, linebreaks: "simple")

  show figure: set block(above: 1.4em, below: 1.5em)
  show figure.caption: it => text(9.5pt, fill: muted, it.body)
  set footnote.entry(separator: line(length: 25%, stroke: 0.5pt + rule))
  show footnote.entry: set text(8.5pt)

  cover(title, subtitle, author, url)
  contents()
  body
}
