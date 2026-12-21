// Interactive widgets. The website build (scripts/build_docs.py) replaces this
// paragraph with book/assets/widgets/<name>.js; the PDF shows a link instead.
#let widget(name) = block(inset: 10pt, fill: rgb("#eaf6ee"), stroke: (left: 2.5pt + rgb("#2e8b47")), width: 100%)[
  ▶ Interactive: #raw(name) - แบบฝึกโต้ตอบ ลองเล่นได้บน#link("https://tossatree.com/cp-website/")[เว็บไซต์]
]
