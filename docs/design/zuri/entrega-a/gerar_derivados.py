"""Derivados da Entrega A da Zuri (identidade visual atualizada).

Uso (na raiz do repositório):  python3 docs/design/zuri/entrega-a/gerar_derivados.py

Regras:
- As matrizes em ./matrizes nunca são alteradas (hash conferido antes de tudo).
- Recorte só da margem transparente, para manter a mesma proporção do arquivo
  anterior em cada lugar (sem deslocar o layout). Nada é esticado: a escala é
  uniforme e a figura não é redesenhada nem recolorida.
- Só redução (Lanczos com transparência pré-multiplicada), nunca ampliação.
- WebP com perdas na cor e alfa sem perdas.
"""
import hashlib, json, pathlib, sys
from PIL import Image

HERE = pathlib.Path(__file__).resolve().parent
ROOT = HERE.parents[3]
PWA = ROOT / "pwa"
MAT = HERE / "matrizes"

def sha(p):
    return hashlib.sha256(pathlib.Path(p).read_bytes()).hexdigest()

for line in (HERE / "SHA256SUMS-matrizes.txt").read_text().split("\n"):
    if line.strip():
        h, name = line.split()
        if sha(HERE / name) != h:
            sys.exit(f"hash diferente: {name}")

def content_box(im, t=8):
    return im.getchannel("A").point(lambda a: 255 if a > t else 0).getbbox()

def crop_to_ratio(im, ratio, top, bottom):
    """Recorte com largura/altura = ratio. top/bottom: margem como fração da altura."""
    x0, y0, x1, y1 = content_box(im)
    ch = y1 - y0
    H = round(ch / (1 - top - bottom))
    W = round(H * ratio)
    if W < x1 - x0:
        sys.exit("a figura não cabe na proporção pedida")
    if H > im.height:  # limitado pela altura do arquivo: mantém a proporção pela largura
        H = im.height
        W = round(H * ratio)
    if W > im.width:  # limitado pela largura do arquivo
        W = im.width
        H = round(W / ratio)
        if H < ch:
            sys.exit("a figura não cabe na proporção pedida")
    cx = (x0 + x1) / 2
    left = round(cx - W / 2)
    left = max(0, min(left, im.width - W))
    bot = min(im.height, round(y1 + bottom * H))
    upper = max(0, bot - H)
    box = (left, upper, left + W, upper + H)
    if box[2] > im.width or box[3] > im.height:
        sys.exit("recorte fora do arquivo")
    return box

def dropped_max_alpha(im, box):
    A = im.getchannel("A")
    m = Image.new("L", im.size, 255)
    m.paste(0, box)
    return max(Image.composite(A, Image.new("L", im.size, 0), m).getextrema())

def reduce(im, w):
    if w > im.width:
        sys.exit("ampliação não permitida")
    if w == im.width:
        return im.copy()
    h = round(im.height * w / im.width)
    return im.convert("RGBa").resize((w, h), Image.LANCZOS).convert("RGBA")

def save_webp(im, path, q, lossless=False):
    if lossless:
        im.save(path, "WEBP", lossless=True, quality=100, method=6, exact=False)
    else:
        im.save(path, "WEBP", quality=q, alpha_quality=100, method=6, exact=False)

report = {}

def record(path, src_box, note):
    im = Image.open(path)
    report[path.name] = {"dim": f"{im.width}x{im.height}", "bytes": path.stat().st_size,
                         "sha256": sha(path), "recorte": src_box, "nota": note}

# Proporções iguais às dos arquivos anteriores (largura/altura)
CARD = 640 / 722            # zuri-*-final.webp
HERO = 1116 / 1259          # zuri-hero-final.webp

# Login: mesma proporção de zuri-acenando-esquerda-1312 (1312x1199), base no limite inferior
# (o clip-path de 4,6% do login continua caindo no punho do moletom).
im = Image.open(MAT / "zuri-login.png")
box = crop_to_ratio(im, 1312 / 1199, top=0.003, bottom=0.0)
c = im.crop(box)
for w in (c.width, round(c.width * 0.75), round(c.width * 0.5)):
    p = PWA / f"zuri-v2-login-{w}.webp"
    save_webp(reduce(c, w), p, 90)
    record(p, box, f"login; alfa descartado fora do recorte <= {dropped_max_alpha(im, box)}")

# Hero: arquivo único, sem redução (1x/2x coberto até 500 px de largura exibida)
im = Image.open(MAT / "zuri-hero.png")
box = crop_to_ratio(im, HERO, top=0.006, bottom=0.006)
c = im.crop(box)
p = PWA / f"zuri-v2-hero-{c.width}.webp"
save_webp(c, p, 85)  # q85: mesmo peso do Hero anterior (imagem LCP)
record(p, box, f"hero; alfa descartado fora do recorte <= {dropped_max_alpha(im, box)}")

# Cards: base alinhada nas três (mesma margem inferior), saída 640 px como antes
for n in ("kids", "teens", "adults"):
    im = Image.open(MAT / f"zuri-{n}.png")
    box = crop_to_ratio(im, CARD, top=0.012, bottom=0.02)
    c = im.crop(box)
    p = PWA / f"zuri-v2-{n}-640.webp"
    save_webp(reduce(c, 640), p, 92)
    record(p, box, f"card {n}; alfa descartado fora do recorte <= {dropped_max_alpha(im, box)}")

# Marca: arquivo inteiro (já quadrado), só reduções
im = Image.open(MAT / "zuri-marca.png")
for w in (64, 128, 256):
    p = PWA / f"marca-zuri-v2-{w}.webp"
    save_webp(reduce(im, w), p, 100, lossless=True)  # degradê de fundo: sem perdas
    record(p, "inteiro", "ícone dos cabeçalhos externos (WebP sem perdas)")
icons = {}
for w in (16, 32, 48):
    p = PWA / f"favicon-v2-{w}.png"
    icons[w] = reduce(im, w)
    icons[w].save(p, "PNG", optimize=True)
    record(p, "inteiro", "favicon")
p = PWA / "favicon.ico"
icons[48].save(p, "ICO", sizes=[(16, 16), (32, 32), (48, 48)], append_images=[icons[16], icons[32]])
record(p, "inteiro", "favicon.ico (16+32+48)")

(HERE / "derivados.json").write_text(json.dumps(report, indent=1, ensure_ascii=False) + "\n")
for k, v in report.items():
    print(k, v["dim"], v["bytes"], v["recorte"], v["nota"])
