"""Derivados da Entrega B da Zuri (formulário de inscrição).

Uso (na raiz do repositório):  python3 docs/design/zuri/entrega-b/gerar_derivados.py

Regras (decisão D1):
- As matrizes em ./matrizes nunca são alteradas (hash conferido antes de tudo).
- Recorte só das margens laterais transparentes. Topo e base ficam inteiros
  (o topete da confirmação está a 3 px do topo e a barra do moletom termina
  na borda inferior).
- O recorte tem 960 px de largura, centrado na figura: o maior derivado sai
  sem reamostragem e os menores são só reduções (nunca ampliação).
- Redução Lanczos com transparência pré-multiplicada.
- WebP q90 na cor, alfa sem perdas.
- Comparação de fidelidade sobre fundos branco, lilás, roxo e escuro.
"""
import hashlib, json, pathlib, sys
from PIL import Image, ImageChops, ImageStat

HERE = pathlib.Path(__file__).resolve().parent
ROOT = HERE.parents[3]
PWA = ROOT / "pwa"
MAT = HERE / "matrizes"
CROP_W = 960
WIDTHS = (960, 720, 480)
QUALITY = 90
FUNDOS = {"branco": (255, 255, 255), "lilas": (239, 229, 252), "roxo": (105, 36, 217), "escuro": (20, 16, 31)}


def sha(p):
    return hashlib.sha256(pathlib.Path(p).read_bytes()).hexdigest()


for line in (HERE / "SHA256SUMS-matrizes.txt").read_text().split("\n"):
    if line.strip():
        h, name = line.split()
        if sha(HERE / name) != h:
            sys.exit(f"hash diferente: {name}")


def content_box(im, t=8):
    return im.getchannel("A").point(lambda a: 255 if a > t else 0).getbbox()


def lateral_crop(im):
    x0, _, x1, _ = content_box(im)
    if x1 - x0 > CROP_W:
        sys.exit("a figura é mais larga que o recorte")
    left = round((x0 + x1) / 2 - CROP_W / 2)
    left = max(0, min(left, im.width - CROP_W))
    return (left, 0, left + CROP_W, im.height)  # altura inteira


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


def over(im, rgb):
    bg = Image.new("RGBA", im.size, rgb + (255,))
    bg.alpha_composite(im)
    return bg.convert("RGB")


def fidelidade(ref, path):
    """Diferença média e máxima (0-255) entre o WebP e a referência sem perdas, por fundo."""
    out = Image.open(path).convert("RGBA")
    res = {}
    for nome, rgb in FUNDOS.items():
        d = ImageChops.difference(over(ref, rgb), over(out, rgb))
        res[nome] = {"media": round(sum(ImageStat.Stat(d).mean) / 3, 2), "max": max(e[1] for e in d.getextrema())}
    alfa_igual = ImageChops.difference(ref.getchannel("A"), out.getchannel("A")).getbbox() is None
    return res, alfa_igual


report = {}
for nome in ("cadastro", "confirmacao"):
    im = Image.open(MAT / f"zuri-{nome}.png").convert("RGBA")
    box = lateral_crop(im)
    c = im.crop(box)
    for w in WIDTHS:
        ref = reduce(c, w)
        p = PWA / f"zuri-v2-{nome}-{w}.webp"
        ref.save(p, "WEBP", quality=QUALITY, alpha_quality=100, method=6, exact=False)
        fid, alfa_igual = fidelidade(ref, p)
        o = Image.open(p)
        report[p.name] = {
            "dim": f"{o.width}x{o.height}", "bytes": p.stat().st_size, "sha256": sha(p),
            "qualidade": QUALITY, "recorte": box, "alfa_descartado_max": dropped_max_alpha(im, box),
            "alfa_identico_a_referencia": alfa_igual, "fidelidade": fid,
        }

(HERE / "derivados.json").write_text(json.dumps(report, indent=1, ensure_ascii=False) + "\n")
for k, v in report.items():
    print(k, v["dim"], v["bytes"], v["recorte"], "alfa descartado", v["alfa_descartado_max"],
          "alfa=", v["alfa_identico_a_referencia"], {f: x["media"] for f, x in v["fidelidade"].items()})
