"""Genera los SVG del README de perfil de GitHub con el estilo de nubedeideas.com."""
import base64, math, re, textwrap, urllib.parse, urllib.request
wrap = lambda txt, w=50: textwrap.wrap(txt, w)
from pathlib import Path

WEB = Path('/Users/nubedeideas/projects/nubeweb/assets/img')
OUT = Path('/Users/nubedeideas/projects/github-profile/assets')
UA = 'Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 Chrome/120 Safari/537.36'

def b64(p, mime):
    return f'data:{mime};base64,' + base64.b64encode(Path(p).read_bytes()).decode()

def esc(t):
    return t.replace('&', '&amp;').replace('<', '&lt;').replace('>', '&gt;')

# ---------- fuentes recortadas a los caracteres usados ----------
USED = {}  # (family, weight) -> set(chars)
def use(family, weight, text):
    USED.setdefault((family, weight), set()).update(text)
    return text

FONT_CACHE = {}
def font_face(family, weight):
    key = (family, weight)
    if key not in FONT_CACHE:
        text = ''.join(sorted(USED[key] | set(' ')))
        url = ('https://fonts.googleapis.com/css2?family=' + family.replace(' ', '+') +
               f':wght@{weight}&text=' + urllib.parse.quote(text))
        css = urllib.request.urlopen(urllib.request.Request(url, headers={'User-Agent': UA})).read().decode()
        furl = re.search(r'url\((https://[^)]+)\)', css).group(1)
        data = urllib.request.urlopen(urllib.request.Request(furl, headers={'User-Agent': UA})).read()
        FONT_CACHE[key] = (f"@font-face{{font-family:'{family}';font-weight:{weight};"
                           f"src:url(data:font/woff2;base64,{base64.b64encode(data).decode()}) format('woff2')}}")
    return FONT_CACHE[key]

class T:
    """Texto SVG que registra sus caracteres para recortar la fuente."""
    FAM = {'dm': 'DM Sans', 'un': 'Unbounded', 'mo': 'JetBrains Mono'}
    def __init__(self):
        self.fonts = set()
    def __call__(self, x, y, text, fam='dm', w=400, size=32, fill='#f5f5f5', extra='', anchor='start', ls=None):
        family = self.FAM[fam]
        use(family, w, text)
        self.fonts.add((family, w))
        stack = {'dm': "'DM Sans',Arial,sans-serif", 'un': "'Unbounded','DM Sans',Arial,sans-serif",
                 'mo': "'JetBrains Mono',Menlo,monospace"}[fam]
        lsp = f' letter-spacing="{ls}"' if ls is not None else ''
        return (f'<text x="{x}" y="{y}" font-family="{stack}" font-weight="{w}" font-size="{size}" '
                f'fill="{fill}" text-anchor="{anchor}" xml:space="preserve"{lsp} {extra}>{esc(text)}</text>')
    def style(self):
        return ''.join(font_face(f, w) for f, w in sorted(self.fonts))

def svg(w, h, title, body, css, t):
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}" role="img">'
            f'<title>{esc(title)}</title><style>{t.style()}{css}</style>{body}</svg>')

LOGO = b64(WEB / 'logo-96.png', 'image/png')
GIRAS_ICON = b64(WEB / 'giras-icon.svg', 'image/svg+xml')
NUBY_ICON = b64(WEB / 'nuby-icon.svg', 'image/svg+xml')
MASCOT = b64(WEB / 'nuby-mascota.webp', 'image/webp')
AVATARS = [b64(WEB / f'avatars/a{i}.jpg', 'image/jpeg') for i in range(9)]
SPARK = 'M12 0c.9 6.4 5.6 11.1 12 12-6.4.9-11.1 5.6-12 12-.9-6.4-5.6-11.1-12-12C6.4 11.1 11.1 6.4 12 0z'
COBRY_MARK = ('<rect width="64" height="64" rx="16" fill="#3b5bfd"/><path d="M 41.9 41.9 A 14 14 0 1 1 41.9 22.1" fill="none" stroke="#ffffff" stroke-width="6.5" stroke-linecap="round"/><circle cx="46" cy="32" r="4.2" fill="#9ebeff"/>')
REDUCE = '@media (prefers-reduced-motion:reduce){*{animation:none!important}}'

def pill(t, x, y, label, bg, fg, w):
    return (f'<rect x="{x}" y="{y}" width="{w}" height="84" rx="42" fill="{bg}"/>'
            + t(x + w / 2, y + 53, label, 'dm', 700, 32, fg, anchor='middle'))

def lines(t, x, y, rows, size, fill, step, w=400):
    return ''.join(t(x, y + i * step, r, 'dm', w, size, fill) for i, r in enumerate(rows))

# ======================= CABECERA =======================
def header():
    t = T()
    b = []
    # Tile oscuro
    b.append('<rect x="1" y="1" width="1078" height="638" rx="48" fill="#1a1a1c" stroke="#2a2a2d" stroke-width="2"/>')
    b.append(f'<image href="{LOGO}" x="72" y="64" width="64" height="64"/>')
    b.append(t(156, 110, 'nubede', 'un', 700, 34, '#f5f5f5', ls=-0.6)[:-7]
             + f'<tspan fill="#38bdf8">{use("Unbounded", 700, "ideas")}</tspan></text>')
    b.append(t(72, 196, 'OSCAR CORTES · INGENIERO DE SOFTWARE · MADRID', 'mo', 400, 22, '#a1a1a8', ls=2))
    b.append(t(72, 330, 'CONVERTIMOS', 'dm', 700, 104, '#f5f5f5', ls=-3))
    b.append(t(72, 468, 'ideas', 'un', 700, 128, '#7dd3fc', ls=-5))
    b.append(f'<g class="spark" transform="translate(540 372)"><path transform="translate(-30 -30) scale(2.5)" d="{SPARK}" fill="#fde047"/></g>')
    b.append(t(72, 584, 'EN PRODUCTOS.', 'dm', 700, 104, '#f5f5f5', ls=-3))
    # Tile blanco con el proceso
    X = 1120
    b.append(f'<rect x="{X+1}" y="1" width="538" height="638" rx="48" fill="#ffffff" stroke="#e4e4e7" stroke-width="2"/>')
    b.append(t(X + 48, 96, 'DE LA IDEA A PRODUCCIÓN', 'mo', 400, 20, '#55555c', ls=2))
    b.append(f'<circle class="live" cx="{X+492}" cy="89" r="8" fill="#16a34a"/>')
    bx = [X + 48, X + 200, X + 352]
    for i, x in enumerate(bx):
        b.append(f'<g class="st st{i}"><rect x="{x}" y="132" width="136" height="136" rx="22" fill="#0b0b0c"/></g>')
    # 01 idea: nube que se dibuja
    b.append(f'<g class="st st0" transform="translate({bx[0]+23} 166) scale(0.9)" fill="none" stroke="#7dd3fc" stroke-width="7" stroke-linecap="round" stroke-linejoin="round">'
             '<path class="draw" pathLength="100" d="M25 60h50a16 16 0 0 0 2-31.8A23 23 0 0 0 32 23a15 15 0 0 0-7 37z"/></g>')
    # 02 desarrollo: bloques
    cols = ['#c4b5fd'] * 3 + ['#a78bfa'] * 3 + ['#8b5cf6'] * 3
    blk = []
    for i, c in enumerate(cols):
        r, k = divmod(i, 3)
        blk.append(f'<rect class="blk b{i}" x="{bx[1]+30+k*28}" y="{162+r*28}" width="22" height="22" rx="4" fill="{c}"/>')
    b.append(f'<g class="st st1">{"".join(blk)}</g>')
    # 03 despliegue: flecha y onda
    cx, cy = bx[2] + 68, 200
    b.append(f'<g class="st st2"><circle class="rip" cx="{cx}" cy="{cy}" r="38" fill="none" stroke="#86efac" stroke-width="3"/>'
             f'<g class="rise"><path d="M{cx} {cy+24}V{cy-24}M{cx-20} {cy-4}l20-20 20 20" fill="none" stroke="#86efac" stroke-width="6" stroke-linecap="round" stroke-linejoin="round"/></g></g>')
    for i, lab in enumerate(['01 idea', '02 desarrollo', '03 despliegue']):
        b.append(t(bx[i], 304, lab, 'mo', 400, 16, '#55555c'))
    b.append(t(X + 48, 420, 'CONSTRUIMOS', 'dm', 700, 42, '#0b0b0c', ls=-1))
    b.append(t(X + 48, 474, 'productos', 'un', 500, 42, '#0b0b0c', ls=-1)[:-7]
             + f'<tspan font-family="\'DM Sans\',Arial,sans-serif" font-weight="700">{use("DM Sans", 700, " QUE")}</tspan></text>')
    b.append(t(X + 48, 528, 'TRABAJAN POR TI.', 'dm', 700, 42, '#0b0b0c', ls=-1))
    css = ('.spark{animation:spin 6s linear infinite}@keyframes spin{to{transform:translate(540px,372px) rotate(360deg)}}'
           '.spark{transform:translate(540px,372px)}'
           '.live{animation:pulse 1.4s ease-in-out infinite}@keyframes pulse{50%{opacity:.25}}'
           '.st{animation:focus 6s infinite}.st1{animation-delay:-4s}.st2{animation-delay:-2s}'
           '@keyframes focus{0%,30%{opacity:1}36%,94%{opacity:.6}100%{opacity:1}}'
           '.draw{stroke-dasharray:100;animation:draw 6s ease-in-out infinite}'
           '@keyframes draw{0%{stroke-dashoffset:100}25%,96%{stroke-dashoffset:0}100%{stroke-dashoffset:100}}'
           '.blk{transform-box:fill-box;transform-origin:center;animation:pop 6s ease-out infinite}'
           + ''.join(f'.b{i}{{animation-name:pop{i}}}@keyframes pop{i}{{0%,{33.3+i*3.3:.1f}%{{transform:scale(0)}}{36+i*3.3:.1f}%,98%{{transform:scale(1)}}100%{{transform:scale(0)}}}}' for i in range(9)) +
           '.rise{animation:rise 6s ease-out infinite}@keyframes rise{0%,66.6%{transform:translateY(30px);opacity:0}70%{opacity:1}92%{transform:translateY(-22px);opacity:1}96%,100%{opacity:0}}'
           '.rip{transform-box:fill-box;transform-origin:center;animation:rip 6s ease-out infinite}@keyframes rip{0%,66.6%{transform:scale(.3);opacity:0}67%{opacity:.9}93%{transform:scale(1.5);opacity:0}100%{opacity:0}}'
           + REDUCE)
    return svg(1660, 640, 'Nubedeideas. Convertimos ideas en productos. De la idea a producción: idea, desarrollo y despliegue.', ''.join(b), css, t)

# ======================= CARD BASE =======================
def card(grad_id, stops, head, visual, css, title):
    g = ''.join(f'<stop offset="{o}" stop-color="{c}"/>' for o, c in stops)
    defs = (f'<defs><linearGradient id="{grad_id}" x1="0" y1="0" x2="1" y2="1">{g}</linearGradient>'
            f'<clipPath id="clip"><rect width="1660" height="620" rx="48"/></clipPath></defs>')
    return defs + f'<g clip-path="url(#clip)"><rect width="1660" height="620" fill="url(#{grad_id})"/>{head}{visual}</g>', css

def head_block(t, label, label_fill, icon, name, fg, body, body_fill, btn, btn_bg, btn_fg, btn_w):
    return (t(72, 96, label, 'mo', 400, 22, label_fill, ls=2) + icon
            + t(200, 216, name, 'dm', 700, 88, fg, ls=-2)
            + lines(t, 72, 300, body, 30, body_fill, 42)
            + pill(t, 72, 500, btn, btn_bg, btn_fg, btn_w))

def giras():
    t = T()
    icon = f'<rect x="72" y="136" width="104" height="104" rx="26" fill="#0c0c0f"/><image href="{GIRAS_ICON}" x="92" y="156" width="64" height="64"/>'
    head = head_block(t, '01 · MÚSICA EN DIRECTO', '#3d4a00', icon, 'GIRAS', '#0c0c0f',
                      wrap('Es tu asistente que gestiona todas las hojas de cálculo, PDF, capturas o calendarios de tu logística, los une en un solo itinerario y envía a cada persona su Day Sheet por WhatsApp. ¿Cambia un horario? Giras lo notifica.'),
                      '#22290a', 'giras.pro →', '#0c0c0f', '#d4f25a', 236)
    S, X0, Y0 = 516, 1072, 52
    cx, cy = X0 + S / 2, Y0 + S / 2
    R, HUB, AV = 0.38 * S, 0.13 * S, 0.085 * S
    v = [f'<defs><radialGradient id="glow"><stop offset="0" stop-color="#daff00" stop-opacity=".22"/><stop offset=".45" stop-color="#daff00" stop-opacity="0"/></radialGradient>'
         + ''.join(f'<clipPath id="av{i}"><circle cx="0" cy="0" r="{AV}"/></clipPath>' for i in range(9)) + '</defs>',
         f'<rect x="{X0}" y="{Y0}" width="{S}" height="{S}" rx="32" fill="#111"/>',
         f'<rect x="{X0}" y="{Y0}" width="{S}" height="{S}" rx="32" fill="url(#glow)"/>']
    css = []
    CYC = 9.0
    pct = lambda s: f'{s / CYC * 100:.2f}%'
    for i in range(9):
        a = math.radians(-90 + i * 40)
        c, s = math.cos(a), math.sin(a)
        ax, ay = cx + R * c, cy + R * s
        x1, y1 = cx + HUB * c, cy + HUB * s
        x2, y2 = cx + (R - AV - 4) * c, cy + (R - AV - 4) * s
        L = math.hypot(x2 - x1, y2 - y1)
        at, arr = 0.6 + i * 0.4, 1.0 + i * 0.4
        v.append(f'<line class="ln l{i}" x1="{x1:.1f}" y1="{y1:.1f}" x2="{x2:.1f}" y2="{y2:.1f}" stroke-width="4" stroke-linecap="round" stroke-dasharray="{L:.1f}"/>')
        css.append(f'.l{i}{{animation:l{i} 9s linear infinite}}@keyframes l{i}{{0%,{pct(at)}{{stroke-dashoffset:{L:.1f};stroke:#25d366;opacity:0}}'
                   f'{pct(at+.01)}{{opacity:.95}}{pct(arr)}{{stroke-dashoffset:0;stroke:#25d366;opacity:.95}}{pct(arr+.15)},97%{{stroke-dashoffset:0;stroke:#daff00;opacity:.45}}100%{{opacity:0;stroke-dashoffset:0}}}}')
        v.append(f'<g transform="translate({ax:.1f} {ay:.1f})"><g class="who w{i}">'
                 f'<circle r="{AV+5}" fill="none" stroke="#333" stroke-width="3"/>'
                 f'<circle class="ring r{i}" r="{AV+5}" fill="none" stroke="#daff00" stroke-width="6"/>'
                 f'<image href="{AVATARS[i]}" x="{-AV}" y="{-AV}" width="{2*AV}" height="{2*AV}" clip-path="url(#av{i})"/>'
                 f'<circle class="shade s{i}" r="{AV}" fill="#111"/>'
                 f'<g class="tick k{i}"><rect x="{AV*0.35}" y="{AV*0.55}" width="46" height="26" rx="13" fill="#fff"/>'
                 + t(AV * 0.35 + 23, AV * 0.55 + 19, '✓✓', 'dm', 700, 16, '#53bdeb', anchor='middle') + '</g></g></g>')
        css.append(f'.r{i},.k{i}{{animation:on{i} 9s infinite}}@keyframes on{i}{{0%,{pct(arr)}{{opacity:0}}{pct(arr+.05)},97%{{opacity:1}}100%{{opacity:0}}}}'
                   f'.s{i}{{animation:sh{i} 9s infinite}}@keyframes sh{i}{{0%,{pct(arr)}{{opacity:.55}}{pct(arr+.1)},97%{{opacity:0}}100%{{opacity:.55}}}}')
        dx, dy = (R - HUB) * c, (R - HUB) * s
        v.append(f'<g transform="translate({x1:.1f} {y1:.1f})"><g class="msg m{i}"><circle r="26" fill="#25d366"/>'
                 '<path transform="translate(-14 -14) scale(1.17)" d="M12 3C7 3 3 6.6 3 11c0 2.4 1.2 4.5 3.1 6L5 21l4.3-2.2c.9.2 1.8.3 2.7.3 5 0 9-3.6 9-8s-4-8.1-9-8.1z" fill="#fff"/></g></g>')
        css.append(f'.m{i}{{opacity:0;animation:m{i} 9s ease-in infinite}}@keyframes m{i}{{0%,{pct(at)}{{transform:translate(0,0);opacity:0}}'
                   f'{pct(at+.01)}{{opacity:1}}{pct(arr)}{{transform:translate({dx:.1f}px,{dy:.1f}px);opacity:1}}{pct(arr+.05)},100%{{transform:translate({dx:.1f}px,{dy:.1f}px);opacity:0}}}}')
    v.append(f'<g class="hub"><image href="{GIRAS_ICON}" x="{cx-0.13*S}" y="{cy-0.13*S}" width="{0.26*S}" height="{0.26*S}"/></g>')
    # Contador: 10 textos que se turnan
    for n in range(10):
        start = 0 if n == 0 else 1.0 + (n - 1) * 0.4
        end = 1.0 + n * 0.4 if n < 9 else 8.7
        bg = '#daff00' if n == 9 else '#222'
        fg = '#111' if n == 9 else '#fff'
        v.append(f'<g class="cnt c{n}"><rect x="{X0+20}" y="{Y0+20}" width="170" height="40" rx="20" fill="{bg}"/>'
                 + t(X0 + 105, Y0 + 47, f'{n}/9 entregados', 'dm', 700, 20, fg, anchor='middle') + '</g>')
        if n == 0:
            kf = f'0%{{opacity:1}}{pct(end)}{{opacity:0}}{pct(8.7)}{{opacity:1}}'
        else:
            kf = f'0%{{opacity:0}}{pct(start)}{{opacity:1}}{pct(end)}{{opacity:0}}'
        css.append(f'.c{n}{{opacity:0;animation:c{n} 9s steps(1) infinite}}@keyframes c{n}{{{kf}}}')
    css.append('.hub{transform-box:fill-box;transform-origin:center;animation:hub .4s ease-in-out infinite}@keyframes hub{50%{transform:scale(1.06)}}'
               '.ln{opacity:0}.ring,.tick{opacity:0}' + REDUCE +
               '@media (prefers-reduced-motion:reduce){.ln{opacity:.45;stroke:#daff00;stroke-dashoffset:0!important}.ring,.tick{opacity:1}.shade{opacity:0}.cnt{opacity:0}.c9{opacity:1}}')
    body, c = card('g', [(0, '#e3fb7f'), (.45, '#d4f25a'), (1, '#9cc21f')], head, ''.join(v), ''.join(css), '')
    return svg(1660, 620, 'Giras: tu asistente de logística de giras. Une hojas de cálculo, PDF, capturas y calendarios en un itinerario y envía a cada persona su Day Sheet por WhatsApp.', body, c, t)

def nuby():
    t = T()
    icon = (f'<rect x="70" y="134" width="108" height="108" rx="28" fill="none" stroke="#fff" stroke-opacity=".55" stroke-width="4"/>'
            f'<image href="{NUBY_ICON}" x="72" y="136" width="104" height="104"/>')
    head = head_block(t, '02 · CONTENIDO CON IA', '#ece6ff', icon, 'NUBY', '#ffffff',
                      wrap('Se ocupa de tus redes: pegas el enlace de tu web, analiza a quién vendes y crea el contenido por ti. Post, carruseles y reels hechos con IA, con tu marca y tus datos reales, programados en Instagram, TikTok y YouTube Shorts.'),
                      '#ffffff', 'nuby.cc →', '#1c1210', '#ffffff', 210)
    v = [f'<image class="mascot" href="{MASCOT}" x="1196" y="150" width="430" height="392"/>']
    rows = [('#ffe1e1', '#ff5a5f', '10', 'ig', '18:00', True), ('#ece6ff', '#7c5cff', '10', 'tt', '19:30', True),
            ('#ffe3cc', '#b45309', '11', 'yt', '10:00', False)]
    X, Y = 900, 196
    for i, (bg, fg, day, net, tm, ok) in enumerate(rows):
        y = Y + i * 84
        v.append(f'<g class="row rw{i}"><rect x="{X}" y="{y}" width="400" height="68" rx="22" fill="#fff"/>'
                 f'<rect x="{X+10}" y="{y+10}" width="48" height="48" rx="14" fill="{bg}"/>'
                 + t(X + 34, y + 30, 'MAY', 'dm', 700, 14, fg, anchor='middle') + t(X + 34, y + 51, day, 'dm', 700, 20, '#14111f', anchor='middle'))
        nx = X + 70
        if net == 'ig':
            v.append(f'<defs><linearGradient id="ig" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#feda75"/><stop offset=".5" stop-color="#d62976"/><stop offset="1" stop-color="#4f5bd5"/></linearGradient></defs>'
                     f'<rect x="{nx}" y="{y+14}" width="40" height="40" rx="12" fill="url(#ig)"/>'
                     f'<rect x="{nx+10}" y="{y+24}" width="20" height="20" rx="6" fill="none" stroke="#fff" stroke-width="3"/><circle cx="{nx+20}" cy="{y+34}" r="5" fill="none" stroke="#fff" stroke-width="3"/>')
        elif net == 'tt':
            v.append(f'<rect x="{nx}" y="{y+14}" width="40" height="40" rx="12" fill="#14111f"/>'
                     f'<path transform="translate({nx+9} {y+23}) scale(.92)" fill="#fff" d="M16.6 2h-3.4v13.4a2.9 2.9 0 1 1-2.9-2.9c.3 0 .6 0 .9.1V9.1a6.3 6.3 0 1 0 5.4 6.3V8.6a8 8 0 0 0 4.4 1.4V6.6a4.5 4.5 0 0 1-4.4-4.6z"/>')
        else:
            v.append(f'<rect x="{nx+2}" y="{y+20}" width="38" height="28" rx="8" fill="#ff0000"/><path d="M{nx+16} {y+27}v14l12-7z" fill="#fff"/>')
        v.append(t(X + 126, y + 43, tm, 'dm', 700, 24, '#14111f'))
        if ok:
            v.append(t(X + 372, y + 44, '✓', 'dm', 700, 24, '#059669', anchor='middle'))
        else:
            v.append(f'<rect x="{X+256}" y="{y+20}" width="128" height="28" rx="14" fill="#d7f75b"/>' + t(X + 320, y + 40, 'programado', 'dm', 700, 16, '#14111f', anchor='middle'))
        v.append('</g>')
    css = ('.mascot{transform-box:fill-box;transform-origin:50% 100%;animation:bob 3s ease-in-out infinite}@keyframes bob{50%{transform:translateY(-10px) rotate(-1.5deg)}}'
           '.row{animation:in 6s ease-out infinite}.rw1{animation-delay:.25s}.rw2{animation-delay:.5s}'
           '@keyframes in{0%{opacity:0;transform:translateX(-24px)}8%,92%{opacity:1;transform:none}100%{opacity:0}}' + REDUCE)
    body, c = card('n', [(0, '#7c5cff'), (.5, '#b25bd0'), (1, '#ff5a5f')], head, ''.join(v), css, '')
    return svg(1660, 620, 'Nuby: se ocupa de tus redes. Crea posts, carruseles y reels con IA, con tu marca, programados en Instagram, TikTok y YouTube Shorts.', body, c, t)

def cobry():
    t = T()
    icon = ('<rect x="70" y="134" width="108" height="108" rx="28" fill="none" stroke="#fff" stroke-opacity=".55" stroke-width="4"/>'
            f'<g transform="translate(72 136) scale(1.625)">{COBRY_MARK}</g>')
    head = head_block(t, '03 · PAGOS', '#dbe4ff', icon, 'COBRY', '#ffffff',
                      wrap('Lleva tu negocio de forma sencilla, sin pelearte con aplicaciones complicadas. Crea facturas que se cobran solas mediante enlaces de pago por WhatsApp y mantén tu dinero siempre a la vista.'),
                      '#eef2ff', 'cobry.app →', '#ffffff', '#1e277e', 240)
    sh = 'filter="url(#bs)"'
    tm = lambda x, y, txt: t(x, y, txt, 'dm', 400, 10, '#667781', anchor='end')
    v = ['<defs><filter id="bs" x="-5%" y="-5%" width="110%" height="120%"><feDropShadow dx="0" dy="1" stdDeviation=".5" flood-opacity=".1"/></filter>'
         '<filter id="cs" x="-20%" y="-20%" width="140%" height="150%"><feDropShadow dx="0" dy="14" stdDeviation="16" flood-color="#0a0e28" flood-opacity=".45"/></filter></defs>',
         '<g transform="translate(1072 56) scale(1.55)">',
         '<rect width="312" height="328" rx="18" fill="#efeae2" filter="url(#cs)"/>',
         '<rect x="136" y="12" width="40" height="20" rx="7" fill="#fff"/>' + t(156, 26, 'Hoy', 'dm', 700, 10.5, '#54656f', anchor='middle'),
         f'<g class="m m1"><rect x="10" y="40" width="262" height="56" rx="12" fill="#fff" {sh}/>'
         + t(19, 58, 'Hola Alba, te paso el enlace para', 'dm', 400, 13, '#111b21') + t(19, 75, 'pagar la factura.', 'dm', 400, 13, '#111b21')
         + tm(264, 89, '10:41') + '</g>',
         f'<g class="m m2"><rect x="10" y="104" width="268" height="164" rx="12" fill="#fff" {sh}/>'
         '<rect x="14" y="108" width="260" height="84" rx="9" fill="#3b5bfd"/>'
         '<rect x="26" y="119" width="22" height="22" rx="7" fill="#fff"/>' + t(37, 134, 'EM', 'dm', 700, 10, '#3b5bfd', anchor='middle')
         + t(55, 134, 'Estudio Marea', 'dm', 700, 11.5, '#ffffff') + t(26, 158, 'Factura FAC-2026-0042', 'dm', 500, 10.5, '#dbe3ff')
         + t(26, 182, '1.210,00 €', 'dm', 700, 22, '#ffffff', ls=-0.6)
         + t(20, 210, 'Paga de forma segura con tarjeta, Apple', 'dm', 400, 11.5, '#667781') + t(20, 225, 'Pay o Google Pay.', 'dm', 400, 11.5, '#667781')
         + t(20, 241, 'link.cobry.app', 'dm', 400, 10.5, '#8696a0') + tm(270, 261, '10:41') + '</g>',
         f'<g class="m m3"><rect x="178" y="276" width="124" height="42" rx="12" fill="#d9fdd3" {sh}/>'
         + t(188, 294, 'Pagado, gracias.', 'dm', 400, 13, '#111b21') + tm(276, 311, '10:44')
         + '<g transform="translate(279 302)" fill="none" stroke="#53bdeb" stroke-width="1.6" stroke-linecap="round" stroke-linejoin="round"><path d="M1 5.5l3 3L10 1.5"/><path d="M6.5 8.5L14 1.5"/></g></g>',
         '</g>']
    css = ('.m{animation:9s ease-out infinite}.m1{animation-name:m1}.m2{animation-name:m2}.m3{animation-name:m3}'
           '@keyframes m1{0%{opacity:0;transform:translateY(8px)}5%,94%{opacity:1;transform:none}100%{opacity:0}}'
           '@keyframes m2{0%,12%{opacity:0;transform:translateY(8px)}18%,94%{opacity:1;transform:none}100%{opacity:0}}'
           '@keyframes m3{0%,40%{opacity:0;transform:translateY(8px)}46%,94%{opacity:1;transform:none}100%{opacity:0}}' + REDUCE)
    body, c = card('c', [(0, '#3b5bfd'), (.45, '#2b47e5'), (1, '#1e277e')], head, ''.join(v), css, '')
    return svg(1660, 620, 'Cobry: lleva tu negocio de forma sencilla, con facturas que se cobran solas mediante enlaces de pago por WhatsApp.', body, c, t)

# ======================= ESTUDIO + STACK =======================
def studio():
    t = T()
    b = ['<rect x="1" y="1" width="1658" height="598" rx="48" fill="#1a1a1c" stroke="#2a2a2d" stroke-width="2"/>']
    b.append(t(72, 150, 'ESTUDIO DE', 'dm', 700, 68, '#f5f5f5', ls=-2))
    b.append(t(72, 228, 'SOFTWARE CREATIVO.', 'dm', 700, 68, '#f5f5f5', ls=-2))
    b.append('<g transform="rotate(-4 260 320)"><rect x="72" y="270" width="400" height="84" rx="20" fill="#fff"/>'
             + t(272, 327, 'ingeniería + IA', 'un', 500, 40, '#0b0b0c', anchor='middle') + '</g>')
    b.append(lines(t, 72, 440, ['Creamos productos que resuelven problemas', 'reales y los convertimos en herramientas',
                                'sencillas, fiables y que trabajan solas.'], 30, '#c4c4ca', 46))
    b.append(t(900, 110, 'STACK', 'mo', 400, 22, '#a1a1a8', ls=2))
    chips = ['Python', 'Django', 'DRF', 'Celery', 'Redis', 'MySQL', 'Vue 3', 'TypeScript', 'Pinia', 'HTMX',
             'Alpine.js', 'Tailwind', 'Remotion', 'AWS Lambda', 'S3', 'Docker', 'Stripe', 'WhatsApp API', 'IA aplicada', 'Automatización']
    x, y = 900, 150
    for name in chips:
        w = int(len(name) * 13.5 + 44)
        if x + w > 1588:
            x, y = 900, y + 68
        b.append(f'<rect x="{x}" y="{y}" width="{w}" height="52" rx="26" fill="none" stroke="#3a3a3f" stroke-width="2"/>'
                 + t(x + w / 2, y + 34, name, 'mo', 400, 22, '#f5f5f5', anchor='middle'))
        x += w + 14
    return svg(1660, 600, 'Estudio de software creativo: ingeniería e IA. Stack: Python, Django, Vue, TypeScript, HTMX, AWS, Docker, Remotion, Stripe y automatización.', ''.join(b), REDUCE, t)

# ======================= CONTACTO =======================
def contact():
    t = T()
    H = 380
    t.fonts.add(('Unbounded', 500))
    b = [f'<defs><clipPath id="cc"><rect width="1660" height="{H}" rx="48"/></clipPath></defs><g clip-path="url(#cc)">',
         f'<rect width="1660" height="{H}" fill="#fff"/>',
         '<path transform="translate(1330 -80) scale(2.4)" d="M50 120h100a32 32 0 0 0 4-63.7A46 46 0 0 0 64 46a30 30 0 0 0-14 74z" fill="none" stroke="#dbeafe" stroke-width="12" stroke-linecap="round" stroke-linejoin="round"/>',
         t(72, 96, 'CONTACTO', 'mo', 400, 22, '#55555c', ls=2),
         t(72, 186, '¿QUIERES CONOCER MÁS ACERCA', 'dm', 700, 60, '#0b0b0c', ls=-1.5),
         t(72, 256, 'DE NUESTROS ', 'dm', 700, 60, '#0b0b0c', ls=-1.5)[:-7]
         + f'<tspan font-family="\'Unbounded\',\'DM Sans\',Arial,sans-serif" font-weight="500" letter-spacing="-1">{use("Unbounded", 500, "proyectos")}</tspan>'
         + f'<tspan>{use("DM Sans", 700, "?")}</tspan></text>']
    icons = [
        '<path transform="translate(-20 -20) scale(1.667)" fill="#0b0b0c" d="M17.5 14.4c-.3-.1-1.8-.9-2-1-.3-.1-.5-.1-.7.1-.2.3-.8 1-.9 1.2-.2.2-.3.2-.6.1-.3-.1-1.3-.5-2.4-1.5-.9-.8-1.5-1.8-1.7-2.1-.2-.3 0-.5.1-.6l.4-.5c.2-.2.2-.3.3-.5.1-.2 0-.4 0-.5l-.9-2.2c-.2-.6-.5-.5-.7-.5h-.6c-.2 0-.5.1-.8.4-.3.3-1 1-1 2.5s1.1 2.9 1.2 3.1c.1.2 2.1 3.2 5.1 4.5.7.3 1.3.5 1.7.6.7.2 1.4.2 1.9.1.6-.1 1.8-.7 2-1.4.2-.7.2-1.3.2-1.4-.1-.2-.3-.3-.6-.4zM12 21.8c-1.8 0-3.5-.5-5-1.4l-.4-.2-3.7 1 1-3.6-.2-.4A9.8 9.8 0 1 1 12 21.8zm8.4-18.2A11.8 11.8 0 0 0 1.7 17.8L0 24l6.3-1.7A11.8 11.8 0 0 0 24 12c0-3.2-1.2-6.1-3.6-8.4z"/>',
        '<g transform="translate(-20 -20) scale(1.667)" fill="none" stroke="#0b0b0c" stroke-width="2" stroke-linejoin="round"><path d="M21.5 3.5 2.7 10.8c-.9.4-.9 1.6.1 1.9l4.7 1.5 1.8 5.6c.2.7 1.1.9 1.6.4l2.6-2.5 4.8 3.5c.6.4 1.4.1 1.6-.6l3.2-15.4c.2-.9-.7-1.6-1.6-1.2z"/><path d="m7.5 14.2 9.8-6.4-7.3 7.3"/></g>',
        '<g transform="translate(-20 -20) scale(1.667)" fill="none" stroke="#0b0b0c" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><rect x="3" y="5" width="18" height="14" rx="2"/><path d="m3 7 9 6 9-6"/></g>']
    for i, ic in enumerate(icons):
        x = 1180 + i * 140
        b.append(f'<rect x="{x}" y="196" width="116" height="116" rx="32" fill="#fff" stroke="#e2e2e6" stroke-width="2"/>'
                 f'<g transform="translate({x + 58} 254)">{ic}</g>')
    b.append('</g>')
    return svg(1660, H, '¿Quieres conocer más acerca de nuestros proyectos? Escríbenos por WhatsApp, Telegram o email.', ''.join(b), '', t)

# Dos pasadas: la primera registra los caracteres, la segunda incrusta las fuentes recortadas.
BUILDERS = {'header.svg': header, 'giras.svg': giras, 'nuby.svg': nuby, 'cobry.svg': cobry, 'studio.svg': studio, 'contact.svg': contact}
_orig = font_face
font_face = lambda f, w: ''
for fn in BUILDERS.values():
    fn()
font_face = _orig
OUT.mkdir(parents=True, exist_ok=True)
for name, fn in BUILDERS.items():
    data = fn()
    (OUT / name).write_text(data)
    print(name, f'{len(data)/1024:.0f} KB')
