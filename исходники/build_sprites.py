"""Мимика: вырезаем область глаз и рта с листа эмоций и накладываем на спрайт.

Лист emotions.png и базовое тело нарисованы в разном масштабе, поэтому
накладка позиционируется по калибровке: сдвиг и масштаб подобраны сравнением
контуров глаз. Нейтральное лицо = сам спрайт без накладки.

Запуск: python build_sprites.py
"""

from pathlib import Path

from PIL import Image, ImageChops, ImageDraw, ImageEnhance, ImageFilter

ROOT = Path(__file__).parent
SRC = ROOT / "source_art"
OUT = ROOT / "assets" / "characters"

# Лицо на листе expressions.png: 3 ряда по 3 головы, каждая 396x410
FACES = {
    "neutral": (128, 60),
    "smile": (550, 60),
    "sad": (962, 60),
    "surprise": (108, 483),
    "stern": (534, 483),
    "shy": (937, 483),
    "cry": (1372, 483),
    "laugh": (95, 905),
    "think": (528, 905),
}
HEAD_W, HEAD_H = 396, 410

# Область глаз и рта внутри головы эмоции
FACE_OFFSET = (58, 104)
FACE_SIZE = (214, 232)

# Та же область на спрайте, в долях от ширины/высоты кадра головы
BODY_FACE = (0.42, 0.10, 0.92, 0.28)

SPRITES = {
    "yuki": "skin_base.png",
    "sakura": "skin_a.png",
    "kaito": "skin_c.png",
}

# Готовый спрайт: 760 px ширины, как уже лежит в assets
SPRITE_BOX = (321, 20, 1131, 2000)
OUT_W = 760


def clear_white(img):
    """Прозрачным делаем только внешний белый фон (заливка от краёв),
    а белое внутри фигуры (одежда) остаётся непрозрачным."""
    img = img.convert("RGBA")
    w, h = img.size
    px = img.load()
    mask = Image.new("L", (w, h), 0)
    mpx = mask.load()

    def white(x, y):
        r, g, b, _ = px[x, y]
        return r > 240 and g > 240 and b > 240

    stack = []
    for x in range(w):
        stack += [(x, 0), (x, h - 1)]
    for y in range(h):
        stack += [(0, y), (w - 1, y)]
    while stack:
        x, y = stack.pop()
        if 0 <= x < w and 0 <= y < h and not mpx[x, y] and white(x, y):
            mpx[x, y] = 255
            stack += [(x + 1, y), (x - 1, y), (x, y + 1), (x, y - 1)]

    for y in range(h):
        for x in range(w):
            if mpx[x, y]:
                r, g, b, _ = px[x, y]
                px[x, y] = (r, g, b, 0)
    return img


def soft_mask(size, feather=26):
    mask = Image.new("L", size, 255)
    draw = ImageDraw.Draw(mask)
    for i in range(feather):
        draw.rectangle((i, i, size[0] - i, size[1] - i), outline=int(255 * i / feather))
    return mask.filter(ImageFilter.GaussianBlur(9))


def body_sprite(name):
    img = clear_white(Image.open(SRC / SPRITES[name]).crop(SPRITE_BOX))
    img = img.resize((OUT_W, int(img.height * OUT_W / img.width)), Image.LANCZOS)
    return img.filter(ImageFilter.UnsharpMask(radius=2, percent=110, threshold=2))


def build(name, face):
    body = body_sprite(name)
    canvas = body.copy()
    if face == "neutral":
        return canvas

    hx, hy = FACES[face]
    head = Image.open(SRC / "expressions.png").crop(
        (hx + FACE_OFFSET[0], hy + FACE_OFFSET[1],
         hx + FACE_OFFSET[0] + FACE_SIZE[0], hy + FACE_OFFSET[1] + FACE_SIZE[1])
    )
    patch = clear_white(head)

    # рамка накладки на спрайте
    box = (245, 96, 574, 364)
    patch = patch.resize((box[2] - box[0], box[3] - box[1]), Image.LANCZOS)
    canvas.paste(patch, (box[0], box[1]), soft_mask(patch.size))
    return ImageEnhance.Color(canvas).enhance(1.02)


def difference_score(a, b):
    """Сравнение областей: помогает проверить, что накладка села по лицу."""
    diff = ImageChops.difference(a.convert("L").crop((0, 0, 760, 700)),
                                 b.convert("L").crop((0, 0, 760, 700)))
    return sum(diff.crop((180, 140, 580, 400)).resize((40, 20)).getdata())


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    for name in SPRITES:
        for face in FACES:
            build(name, face).save(OUT / f"{name}_{face}.png")
        print(name, "-", len(FACES), "эмоций")


if __name__ == "__main__":
    main()
