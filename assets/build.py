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
    lines = [(18, 102), (40, 84), (62, 96), (84, 58)]
    card('blog', 'Diario di bordo', 'My blog, with comments and a newsletter', ''.join(
        f'<path class="l" d="M12 {y}H{x}" pathLength="1" style="animation-delay:{i * .55}s"/>' for i, (y, x) in enumerate(lines)) + c(72, 84, 5, f'class="p" {full(SUN)}'),
         '@keyframes w{0%{stroke-dashoffset:1}12%,88%{stroke-dashoffset:0}100%{stroke-dashoffset:0;opacity:0}}@keyframes p{50%{opacity:.15}}.l{stroke-dasharray:1;animation:w 8s ease-out infinite both}.p{animation:p 1.1s ease-in-out infinite}')
    wheel = lambda x, r: f'<g class="x" style="{spin(x, 100 - r)}">' + c(x, 100 - r, r) + ''.join(f'<path d="M{x} {100 - r}V{100 - 2 * r}" transform="rotate({a} {x} {100 - r})"/>' for a in range(0, 360, 60)) + '</g>'
    card('sabotage', 'Sabotage', 'Multiplayer card game on a 1930s train', wheel(28, 26) + wheel(92, 26) + '<path d="M28 74H92" stroke="%s" class="rod"/>' % SUN +
         '<path class="rail" d="M-60 106H240" stroke-dasharray="18 12"/>' + ''.join(c(110, 26, 7, f'class="s" style="animation-delay:{d}s" {full("#fff")}') for d in (0, 1, 2)),
         '@keyframes t{to{transform:rotate(360deg)}}@keyframes r{to{stroke-dashoffset:30}}@keyframes f{0%{opacity:.7;transform:none}100%{opacity:0;transform:translate(-70px,-26px) scale(2)}}@keyframes o{0%,100%{transform:translate(0,-12px)}25%{transform:translate(12px,0)}50%{transform:translate(0,12px)}75%{transform:translate(-12px,0)}}'
         '.x{animation:t 3s linear infinite}.rail{animation:r .5s linear infinite}.s{animation:f 3s ease-out infinite both;' + spin(110, 26) + '}.rod{animation:o 3s linear infinite}')
    star = ' '.join(f'{60 + r * math.sin(math.pi * i / 5):.1f},{60 - r * math.cos(math.pi * i / 5):.1f}' for i, r in enumerate([46, 20] * 5))
    tips = ''.join(c(round(60 + 46 * math.sin(2 * math.pi * i / 5), 1), round(60 - 46 * math.cos(2 * math.pi * i / 5), 1), 5, full(SUN)) for i in range(5))
    card('bang', 'BANG! Online', 'The Wild West card game, in real time', c(60, 60, 50, 'class="b"') + f'<g class="x"><polygon points="{star}" stroke="{SUN}"/>{tips}</g>',
         '@keyframes q{0%,60%,100%{transform:rotate(0)}10%{transform:rotate(-14deg)}22%{transform:rotate(10deg)}34%{transform:rotate(-5deg)}46%{transform:rotate(2deg)}}@keyframes b{0%{transform:scale(.4);opacity:.9}35%,100%{transform:scale(1.35);opacity:0}}.x{animation:q 4s ease-out infinite;' + spin(60, 60) + '}.b{animation:b 4s ease-out infinite;' + spin(60, 60) + '}')
    arc = [(60 + 56 * math.cos(math.pi * (1 + i / 7)), 88 + 60 * math.sin(math.pi * (1 + i / 7))) for i in range(8)]
    card('thechosen', 'The Chosen Companion', 'Study the series, one episode at a time', '<path d="M4 88A56 60 0 0 1 116 88" stroke-opacity=".35"/>' +
         ''.join(c(f'{x:.1f}', f'{y:.1f}', 6, f'class="e" style="animation-delay:{i * .5}s" {full(SUN)}') for i, (x, y) in enumerate(arc)) + '<path d="M36 92C44 86 54 86 60 92C66 86 76 86 84 92V70C76 64 66 64 60 70C54 64 44 64 36 70ZM60 70V92"/>',
         '@keyframes e{0%,8%{opacity:.18}14%,70%{opacity:1}82%,100%{opacity:.18}}.e{animation:e 6.5s ease-in-out infinite both}')
    card('lupus', 'Lupus Master', 'A narrator’s right hand for Lupus in Fabula', f'<clipPath id="mo">{c(60, 54, 40)}</clipPath>' + c(60, 54, 40, full(LIGHT)) + '<g clip-path="url(#mo)">' + c(60, 54, 41, 'class="x" ' + full('#122455')) + '</g>' + c(60, 54, 40, 'stroke-opacity=".5"') +
         f'<path class="c" d="M8 92H62M36 104H104" stroke="#fff" stroke-opacity=".6"/>',
         '@keyframes m{0%{transform:translateX(-86px)}50%{transform:translateX(22px)}100%{transform:translateX(86px)}}@keyframes c{50%{transform:translateX(16px)}}.x{animation:m 12s ease-in-out infinite alternate}.c{animation:c 9s ease-in-out infinite}')
    card('mostri', 'Matematica Mostri', 'Maths with monsters, for kids', f'<g class="x"><path d="M18 104V58C18 32 36 14 60 14S102 32 102 58V104L88 94L74 104L60 94L46 104L32 94Z" fill="{BLUE}" stroke="none"/><path d="M34 22L26 6M86 22L94 6" stroke="{BLUE}" stroke-width="6"/>'
         + c(60, 50, 19, full('#fff')) + f'<g class="y">{c(60, 50, 9, full("#0A1330"))}</g><path d="M46 80Q60 90 74 80" stroke="#fff"/></g>',
         '@keyframes j{0%,55%,100%{transform:none}62%{transform:scale(1.06,.9)}74%{transform:translateY(-12px) scale(.97,1.05)}86%{transform:scale(1.04,.95)}}@keyframes y{0%,20%{transform:translateX(-7px)}28%,48%{transform:translateX(7px)}56%,100%{transform:none}}.x{animation:j 4s ease-in-out infinite;' + spin(60, 104) + '}.y{animation:y 4s ease-in-out infinite}')
    card('inglese', 'English B1', 'Free practice for the exam, marked for you', '<path d="M16 16H104A10 10 0 0 1 114 26V74A10 10 0 0 1 104 84H54L34 104V84H16A10 10 0 0 1 6 74V26A10 10 0 0 1 16 16Z"/>' + ''.join(c(x, 50, 7, f'class="d" style="animation-delay:{i * .18}s" {full(SUN if i == 1 else "#fff")}') for i, x in enumerate((36, 60, 84))),
         '@keyframes d{0%,45%,100%{transform:none}20%{transform:translateY(-12px)}}.d{animation:d 1.9s ease-in-out infinite}')


if __name__ == '__main__':
    header('light', '#0F1B2A', '#4A6076')
    header('dark', '#FFFFFF', '#9FB6D3')
    cards()
