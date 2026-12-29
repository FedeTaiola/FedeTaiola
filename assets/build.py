# Draws the header and the cards of this profile as animated SVGs. Text is turned into outlines, so no font has to load.
# python assets/build.py     (needs fontTools and Poppins, https://fonts.google.com/specimen/Poppins)
import math, os, sys
from pathlib import Path
from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.pens.transformPen import TransformPen
from fontTools.ttLib import TTFont

HERE = Path(__file__).parent
FONTS = Path(sys.argv[1]) if len(sys.argv) > 1 else Path(os.environ['LOCALAPPDATA']) / 'Microsoft/Windows/Fonts'
SKY, BLUE, DEEP, SUN, LIGHT = '#4CC2FF', '#2B95EE', '#0067C0', '#FCAD51', '#FEC279'
STILL = '@media (prefers-reduced-motion:reduce){*{animation:none!important}}'


def text(s, size, x, y, weight='Regular', middle=False):
    f = TTFont(FONTS / f'Poppins-{weight}.ttf')
    g, cmap, k = f.getGlyphSet(), f.getBestCmap(), size / f['head'].unitsPerEm
    names = [cmap[ord(c)] for c in s]
    if middle:
        x -= sum(g[n].width for n in names) * k / 2
    d = ''
    for n in names:
        p = SVGPathPen(g, ntos=lambda v: f'{v:.1f}'.rstrip('0').rstrip('.'))
        g[n].draw(TransformPen(p, (k, 0, 0, -k, x, y)))
        d += p.getCommands()
        x += g[n].width * k
    return d


def header(name, ink, soft):
    w, h, waves = 1280, 340, ''
    for i in range(7):
        y, a, n, ph = 238 + i * 13, 17 - i * 1.2, 1 + i % 2, i * .75
        f = lambda x: y + a * math.sin(2 * math.pi * n * x / w + ph) + a * .4 * math.sin(4 * math.pi * x / w + ph * 1.7)
        d = 'M' + ' '.join(f'{x} {f(x):.1f}' for x in range(0, 2 * w + 1, 20))
        waves += f'<path d="{d}" stroke="{[SKY, BLUE, DEEP][i % 3]}" stroke-opacity="{.95 - i * .11:.2f}" style="animation:go {24 + i * 5}s linear infinite{" reverse" if i % 2 else ""}"/>'
    (HERE / f'header-{name}.svg').write_text(f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" role="img" aria-label="Federico Taiola. I build things with AI, and ship them.">
<defs><linearGradient id="f"><stop stop-color="#fff" stop-opacity="0"/><stop offset=".18" stop-color="#fff"/><stop offset=".82" stop-color="#fff"/><stop offset="1" stop-color="#fff" stop-opacity="0"/></linearGradient>
<mask id="m"><rect width="{w}" height="{h}" fill="url(#f)"/></mask><linearGradient id="s" x1="0" y1="0" x2="0" y2="1"><stop stop-color="{LIGHT}"/><stop offset="1" stop-color="{SUN}"/></linearGradient>
<clipPath id="sea"><path d="M0 0H{w}V236H0Z"/></clipPath>
<style>@keyframes go{{to{{transform:translateX(-{w}px)}}}}@keyframes rise{{from{{transform:translateY(90px)}}to{{transform:none}}}}@keyframes bob{{50%{{transform:translateY(6px)}}}}@keyframes in{{from{{opacity:0;transform:translateY(12px)}}to{{opacity:1;transform:none}}}}
.sun{{animation:rise 1.8s cubic-bezier(.2,1.2,.35,1) both}}.sun circle{{animation:bob 7s ease-in-out 2s infinite}}.a{{animation:in .9s ease-out .2s both}}.b{{animation:in .9s ease-out .5s both}}{STILL}</style></defs>
<g clip-path="url(#sea)"><g class="sun"><circle cx="1010" cy="206" r="44" fill="url(#s)"/></g></g>
<g mask="url(#m)" fill="none" stroke-width="2" stroke-linecap="round">{waves}</g>
<path class="a" d="{text('Federico Taiola', 84, w / 2, 118, middle=True)}" fill="{ink}"/>
<path class="b" d="{text('I build things with AI, and ship them.', 27, w / 2, 172, middle=True)}" fill="{soft}"/></svg>
''', encoding='utf8', newline='\n')


def spin(cx, cy):
    return f'transform-origin:{cx}px {cy}px;'


def card(file, title, sub, art, css=''):
    w, h = 640, 190
    (HERE / f'{file}.svg').write_text(f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" role="img" aria-label="{title.replace('&', '&amp;')}">
<defs><linearGradient id="n" x1="0" y1="0" x2="1" y2="1"><stop stop-color="#1B3674"/><stop offset="1" stop-color="#0A1330"/></linearGradient><clipPath id="r"><rect width="{w}" height="{h}" rx="22"/></clipPath>
<style>{css}{STILL}</style></defs>
<g clip-path="url(#r)"><rect width="{w}" height="{h}" fill="url(#n)"/>
<g transform="translate(470 35)" fill="none" stroke="{SKY}" stroke-width="3" stroke-linecap="round" stroke-linejoin="round">{art}</g></g>
<path d="{text(title, 31, 38, 92)}" fill="#fff"/><path d="{text(sub, 18, 38, 126)}" fill="#A9C4EE"/></svg>
''', encoding='utf8', newline='\n')


def cards():
    c = lambda x, y, r, extra='': f'<circle cx="{x}" cy="{y}" r="{r}" {extra}/>'
    full = lambda col: f'fill="{col}" stroke="none"'
    ticks = ''.join(f'<path d="M60 8V16" transform="rotate({a} 60 60)"/>' for a in range(0, 360, 30))
    card('portfolio', 'fedetaiola.com', 'My portfolio, as a 3D sea chart', c(60, 60, 56) + ticks +
         f'<g class="x"><path d="M60 22L69 60H51Z" {full(SUN)}/><path d="M60 98L69 60H51Z" {full(BLUE)}/></g>' + c(60, 60, 4, full('#fff')),
         '@keyframes k{0%,100%{transform:rotate(-24deg)}30%{transform:rotate(38deg)}55%{transform:rotate(8deg)}75%{transform:rotate(27deg)}}.x{animation:k 9s ease-in-out infinite;' + spin(60, 60) + '}')
    card('blog', 'A voce alta', 'My blog. Then it is your turn to reply', ''.join(c(60, 60, 54, f'class="x" style="animation-delay:-{i * 1.5}s"') for i in range(3)) + c(60, 60, 15, f'class="y" {full(SUN)}'),
         '@keyframes x{0%{transform:scale(.3);opacity:0}20%{opacity:1}100%{transform:none;opacity:0}}@keyframes y{0%,100%{transform:none}20%{transform:scale(1.18)}45%{transform:scale(.96)}65%{transform:scale(1.1)}}.x{animation:x 4.5s ease-out infinite;' + spin(60, 60) + '}.y{animation:y 1.5s ease-in-out infinite;' + spin(60, 60) + '}')
    wheel = lambda x, r: f'<g class="x" style="{spin(x, 100 - r)}">' + c(x, 100 - r, r) + ''.join(f'<path d="M{x} {100 - r}V{100 - 2 * r}" transform="rotate({a} {x} {100 - r})"/>' for a in range(0, 360, 60)) + '</g>'
    card('sabotage', 'Sabotage', 'Multiplayer card game on a 1930s train', wheel(28, 26) + wheel(92, 26) + '<path d="M28 74H92" stroke="%s" class="rod"/>' % SUN +
         '<path class="rail" d="M-60 106H240" stroke-dasharray="18 12"/>' + ''.join(c(110, 26, 7, f'class="s" style="animation-delay:{d}s" {full("#fff")}') for d in (0, 1, 2)),
         '@keyframes t{to{transform:rotate(360deg)}}@keyframes r{to{stroke-dashoffset:30}}@keyframes f{0%{opacity:.7;transform:none}100%{opacity:0;transform:translate(-70px,-26px) scale(2)}}@keyframes o{0%,100%{transform:translate(0,-12px)}25%{transform:translate(12px,0)}50%{transform:translate(0,12px)}75%{transform:translate(-12px,0)}}'
         '.x{animation:t 3s linear infinite}.rail{animation:r .5s linear infinite}.s{animation:f 3s ease-out infinite both;' + spin(110, 26) + '}.rod{animation:o 3s linear infinite}')
    card('inglese', 'English B1', 'Free practice for the exam, marked for you', '<path d="M16 16H104A10 10 0 0 1 114 26V74A10 10 0 0 1 104 84H54L34 104V84H16A10 10 0 0 1 6 74V26A10 10 0 0 1 16 16Z"/>' + ''.join(c(x, 50, 7, f'class="d" style="animation-delay:{i * .18}s" {full(SUN if i == 1 else "#fff")}') for i, x in enumerate((36, 60, 84))),
         '@keyframes d{0%,45%,100%{transform:none}20%{transform:translateY(-12px)}}.d{animation:d 1.9s ease-in-out infinite}')
    card('swipe', 'Swipe Esplora File', 'Two fingers to go back in File Explorer', '<rect x="2" y="16" width="116" height="88" rx="10"/><path d="M2 38H118" stroke-opacity=".45"/>' +
         f'<g class="x"><circle cx="24" cy="71" r="17" {full(BLUE)}/><path d="M32 71H16M23 64L16 71L23 78" stroke="#fff"/></g><g class="y">' + c(66, 112, 6, full(SUN)) + c(84, 112, 6, full(SUN)) + '</g>',
         '@keyframes a{0%,12%{transform:translateX(-24px);opacity:0}45%,70%{transform:none;opacity:1}85%,100%{transform:none;opacity:0}}@keyframes g{0%,12%{transform:translateX(-46px)}45%,70%{transform:none}85%,100%{transform:none;opacity:0}}.x{animation:a 4s cubic-bezier(.3,1.2,.4,1) infinite both}.y{animation:g 4s cubic-bezier(.3,1.2,.4,1) infinite both}')
    pages = ((8, 6), (84, 6), (8, 82), (84, 82))
    card('kb', 'Personal AI KB', 'Notes that let an AI already know you', ''.join(f'<path class="l" d="M{x + 14} {y + 16}L60 60" pathLength="1" style="animation-delay:{i * .6}s"/>' for i, (x, y) in enumerate(pages)) +
         ''.join(f'<rect x="{x}" y="{y}" width="28" height="32" rx="5" fill="#152A63"/><path d="M{x + 8} {y + 12}H{x + 20}M{x + 8} {y + 20}H{x + 16}" stroke-width="2.4"/>' for x, y in pages) + c(60, 60, 17, 'class="x" ' + full(SUN)),
         '@keyframes l{0%{stroke-dashoffset:1}30%,85%{stroke-dashoffset:0}100%{stroke-dashoffset:-1}}@keyframes x{50%{transform:scale(1.14)}}.l{stroke-dasharray:1;animation:l 4.8s ease-in-out infinite both}.x{animation:x 2.4s ease-in-out infinite;' + spin(60, 60) + '}')


def small(file, title, sub, art, css):
    w, h = 400, 200
    (HERE / f'{file}.svg').write_text(f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" role="img" aria-label="{title}. {sub}">
<defs><linearGradient id="n" x1="0" y1="0" x2="1" y2="1"><stop stop-color="#1B3674"/><stop offset="1" stop-color="#0A1330"/></linearGradient><style>{css}{STILL}</style></defs>
<rect width="{w}" height="{h}" rx="20" fill="url(#n)"/>
<g transform="translate(28 24) scale(.6)" fill="none" stroke="{SKY}" stroke-width="5" stroke-linecap="round" stroke-linejoin="round">{art}</g>
<path d="{text(title, 27, 28, 140)}" fill="#fff"/><path d="{text(sub, 18, 28, 169)}" fill="#A9C4EE"/></svg>
''', encoding='utf8', newline='\n')


def smalls():
    c = lambda x, y, r, extra='': f'<circle cx="{x}" cy="{y}" r="{r}" {extra}/>'
    sun = f'fill="{SUN}" stroke="none"'
    page = lambda x, y, extra='': f'<rect x="{x}" y="{y}" width="50" height="74" rx="8" fill="#152A63" {extra}/>'
    small('hand', 'Hand Gesture Mouse', 'Move the cursor with your hand', c(40, 40, 24, f'class="r" stroke="{SUN}"') + '<path class="x" d="M40 40L92 62L68 70L60 94Z" fill="#152A63"/>',
          '@keyframes m{0%,100%{transform:none}30%{transform:translate(16px,-14px)}60%{transform:translate(-14px,12px)}}@keyframes r{0%,50%{transform:scale(.3);opacity:0}60%{opacity:1}100%{transform:scale(1.3);opacity:0}}.x{animation:m 5s ease-in-out infinite}.r{animation:r 5s ease-out infinite;' + spin(40, 40) + '}')
    small('blackjack', 'Blackjack Detection', 'Reads the cards on the table', f'<g transform="rotate(-9 40 60)">{page(12, 24)}</g><g transform="rotate(8 80 60)">{page(56, 24)}</g><path class="x" d="M0 24V6H18M102 6H120V24M120 96V114H102M18 114H0V96" stroke="{SUN}"/>',
          '@keyframes x{0%,100%{transform:scale(1.08);opacity:.35}45%,65%{transform:none;opacity:1}}.x{animation:x 3s ease-in-out infinite;' + spin(60, 60) + '}')
    small('ytdash', 'YouTube AI Dashboard', 'What the numbers of a channel say', ''.join(f'<path class="x" d="M{x} 108V{y}" stroke-width="16" stroke="{k}" style="transform-origin:{x}px 108px;animation-delay:{i * .25}s"/>' for i, (x, y, k) in enumerate(((16, 74, DEEP), (46, 50, BLUE), (76, 62, SKY), (106, 20, SUN)))),
          '@keyframes x{0%,100%{transform:scaleY(.55)}50%{transform:none}}.x{animation:x 4s ease-in-out infinite}')
    small('plant', 'Smart Vase', 'A plant that waters itself, on ESP32', '<path d="M32 78H88L80 114H40Z"/><g class="x"><path d="M60 78V44M60 56C40 56 32 44 32 28C50 28 60 38 60 56M60 46C60 28 72 18 90 18C90 36 78 46 60 46"/></g>' + f'<path class="d" d="M104 40C112 52 112 60 104 60S96 52 104 40Z" {sun}/>',
          '@keyframes x{50%{transform:rotate(5deg)}}@keyframes d{0%{transform:translateY(-30px);opacity:0}30%{opacity:1}80%,100%{transform:translateY(44px);opacity:0}}.x{animation:x 5s ease-in-out infinite;' + spin(60, 78) + '}.d{animation:d 2.6s ease-in infinite}')
    small('voto', 'Guida al voto', 'How local elections work in Italy', f'<g class="x"><rect x="40" y="16" width="40" height="46" rx="4" fill="#fff" stroke="none"/><path d="M50 38L58 46L71 30" stroke="{SUN}"/></g><rect x="10" y="60" width="100" height="54" rx="8" fill="#152A63"/><path d="M34 60H86" stroke="#fff"/>',
          '@keyframes x{0%{transform:translateY(-22px);opacity:0}25%,50%{transform:none;opacity:1}85%,100%{transform:translateY(46px);opacity:1}}.x{animation:x 4s ease-in-out infinite}')
    small('briscola', 'BriscolaGPT', 'The Italian card game, against an AI', ''.join(f'<g class="k{i}">{page(35, 22, f"stroke={chr(34)}{k}{chr(34)}")}</g>' for i, k in enumerate((BLUE, SKY, SUN))),
          '@keyframes p{0%,100%{transform:rotate(-6deg)}50%{transform:rotate(-24deg)}}@keyframes q{0%,100%{transform:rotate(6deg)}50%{transform:rotate(24deg)}}.k0,.k1,.k2{' + spin(60, 118) + '}.k0{animation:p 4s ease-in-out infinite}.k2{animation:q 4s ease-in-out infinite}')
    wheel = lambda x: f'<g class="x" style="{spin(x, 86)}">' + c(x, 86, 14, f'fill="#152A63" stroke="{SUN}"') + f'<path d="M{x} 78V94M{x - 8} 86H{x + 8}" stroke="{SUN}" stroke-width="3"/></g>'
    small('cars', 'Luxury Cars', 'A dealership, built with Symfony', '<path d="M4 86V66C16 58 26 58 34 56L50 38H82L100 58C112 60 116 66 116 86Z"/>' + wheel(30) + wheel(90) + '<path class="r" d="M-6 108H126" stroke-dasharray="20 14" stroke-opacity=".5"/>',
          '@keyframes x{to{transform:rotate(360deg)}}@keyframes r{to{stroke-dashoffset:34}}.x{animation:x 1.8s linear infinite}.r{animation:r .6s linear infinite}')
    small('quizsw', 'Software Eng. Quiz', 'Practice for the exam, with history', ''.join(f'<path class="x" d="M8 {y}L18 {y + 10}L34 {y - 10}" pathLength="1" stroke="{SUN}" style="animation-delay:{i * .5}s"/><path d="M54 {y}H{x}"/>' for i, (y, x) in enumerate(((26, 112), (62, 94), (98, 106)))),
          '@keyframes x{0%{stroke-dashoffset:1}18%,85%{stroke-dashoffset:0;opacity:1}100%{stroke-dashoffset:0;opacity:0}}.x{stroke-dasharray:1;animation:x 5s ease-out infinite both}')
    small('quiztlc', 'Telecom Law Quiz', 'Practice for the exam, with history', f'<path d="M60 52L38 114M60 52L82 114M46 92H74"/>' + c(60, 44, 8, sun) + ''.join(f'<path class="x" d="{d}" style="animation-delay:{i * .4}s"/>' for i, d in enumerate(('M40 62A26 26 0 0 1 40 26M80 62A26 26 0 0 0 80 26', 'M24 76A46 46 0 0 1 24 12M96 76A46 46 0 0 0 96 12'))),
          '@keyframes x{0%,100%{opacity:.15}40%{opacity:1}}.x{animation:x 2.4s ease-in-out infinite both}')


# The links: one pill each, readable on a light and on a dark page.
def links():
    art = {
        'Portfolio': f'<circle cx="12" cy="12" r="10"/><g class="x"><path d="M12 5L15 12H9Z" fill="{SUN}" stroke="none"/><path d="M12 19L15 12H9Z" fill="{SKY}" stroke="none"/></g>',
        'Blog': f'<path d="M5 19L6 14L16 4L20 8L10 18Z"/><path d="M13 21H21" stroke="{SUN}"/>',
        'YouTube': f'<rect x="1" y="4" width="22" height="16" rx="5"/><path d="M10 8.5L16 12L10 15.5Z" fill="{SUN}" stroke="none"/>',
        'Instagram': f'<rect x="2" y="2" width="20" height="20" rx="6"/><circle cx="12" cy="12" r="4.6"/><circle cx="17.6" cy="6.4" r="1.6" fill="{SUN}" stroke="none"/>',
        'LinkedIn': f'<rect x="2" y="2" width="20" height="20" rx="4"/><path d="M7 10V17M11.5 17V10M11.5 13C11.5 9.5 17 9.5 17 13V17"/><circle cx="7" cy="6.8" r="1.5" fill="{SUN}" stroke="none"/>',
        'All links': f'<path d="M4 6H20M4 12H20M4 18H13"/><circle cx="19" cy="18" r="2" fill="{SUN}" stroke="none"/>'}
    f = TTFont(FONTS / 'Poppins-Regular.ttf')
    g, cmap, k = f.getGlyphSet(), f.getBestCmap(), 16 / f['head'].unitsPerEm
    for n, a in art.items():
        w = round(52 + sum(g[cmap[ord(ch)]].width for ch in n) * k + 20)
        (HERE / f'link-{n.lower().replace(" ", "-")}.svg').write_text(f'''<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="44" viewBox="0 0 {w} 44" role="img" aria-label="{n}">
<defs><linearGradient id="n" x1="0" y1="0" x2="1" y2="1"><stop stop-color="#24458F"/><stop offset="1" stop-color="#152A63"/></linearGradient><style>@keyframes k{{0%,100%{{transform:rotate(-24deg)}}50%{{transform:rotate(38deg)}}}}.x{{animation:k 7s ease-in-out infinite;transform-origin:12px 12px}}{STILL}</style></defs>
<rect width="{w}" height="44" rx="22" fill="url(#n)"/><g transform="translate(18 10)" fill="none" stroke="{SKY}" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">{a}</g>
<path d="{text(n, 16, 52, 28)}" fill="#fff"/></svg>
''', encoding='utf8', newline='\n')


if __name__ == '__main__':
    header('light', '#0F1B2A', '#4A6076')
    header('dark', '#FFFFFF', '#9FB6D3')
    cards()
    smalls()
    links()
