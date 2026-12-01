"""Графика: фоны, портреты, гости, снег, диалог, повествование и кнопки."""

import random
from pathlib import Path

import pygame

from config import (
    ACCENT,
    BG_BOTTOM,
    BG_TOP,
    CHOICE_H,
    CHOICE_STEP,
    CHOICE_W_MAX,
    CHOICE_X,
    DIM,
    FADE_SPEED,
    GUEST_GAP,
    GUEST_H,
    LINE_HEIGHT,
    NARRATIVE,
    PANEL_EDGE,
    PORTRAIT_H,
    PORTRAIT_Y,
    POSITIONS,
    SLIDE_SPEED,
    SNOW,
    SNOW_ALPHA,
    STORY_LINE_HEIGHT,
    TEXT,
    H,
    W,
)
from story import CHARACTERS

ASSETS = Path(__file__).parent / "assets"


def wrap_text(font, text, max_width):
    lines = []
    for paragraph in text.split("\n"):
        if not paragraph.strip():
            lines.append("")
            continue
        line = ""
        for word in paragraph.split(" "):
            test = (line + " " + word).strip()
            if font.size(test)[0] <= max_width:
                line = test
            else:
                if line:
                    lines.append(line)
                line = word
        lines.append(line)
    return lines


def make_background():
    surface = pygame.Surface((W, H)).convert()
    for y in range(H):
        t = y / H
        color = tuple(int(BG_TOP[i] + (BG_BOTTOM[i] - BG_TOP[i]) * t) for i in range(3))
        surface.fill(color, (0, y, W, 1))
    return surface


def load_background(name):
    path = ASSETS / "bg" / f"{name}_wide.jpg"
    if path.exists():
        image = pygame.image.load(str(path)).convert()
        return pygame.transform.smoothscale(image, (W, H))
    return make_background()


class Snowfall:
    """Снег с прозрачностью: на улице рисуется мягко, не мешая тексту."""

    def __init__(self, count=140, alpha=SNOW_ALPHA):
        self.alpha = alpha
        self.flakes = [
            [random.uniform(0, W), random.uniform(-H, H),
             random.uniform(0.4, 1.6), random.uniform(1, 4)]
            for _ in range(count)
        ]

    def update(self, dt):
        for flake in self.flakes:
            flake[1] += flake[2] * 60 * dt
            if flake[1] > H:
                flake[1] = -5

    def draw(self, screen):
        layer = pygame.Surface((W, H), pygame.SRCALPHA)
        for x, y, _, radius in self.flakes:
            pygame.draw.circle(layer, (*SNOW, self.alpha), (int(x), int(y)), int(radius))
        screen.blit(layer, (0, 0))


class Portrait:
    """Главный персонаж: выезд снизу, смена позиции."""

    def __init__(self, hero):
        self.hero = hero
        self.image = self._load(hero)
        self.shift = 0.0
        self.emotion = "neutral"
        self.aura = None
        self.x = POSITIONS["center"]

    def _load(self, hero, emotion="neutral"):
        path = ASSETS / "characters" / f"{hero}_{emotion}.png"
        if not path.exists():
            path = ASSETS / "characters" / f"{hero}_neutral.png"
        if not path.exists():
            return None
        image = pygame.image.load(str(path)).convert_alpha()
        ratio = PORTRAIT_H / image.get_height()
        return pygame.transform.smoothscale(
            image, (int(image.get_width() * ratio), PORTRAIT_H)
        )

    def set(self, hero, position="center", emotion="neutral"):
        if hero != self.hero or emotion != getattr(self, "emotion", "neutral"):
            self.hero = hero
            self.emotion = emotion
            self.image = self._load(hero, emotion)
            self.shift = 0.0
        self.x = POSITIONS.get(position, 0.5)

    def update(self, dt):
        if self.shift < 1.0:
            self.shift = min(1.0, self.shift + SLIDE_SPEED * dt)

    def draw(self, screen):
        if self.image is None:
            return
        ease = 1 - (1 - self.shift) ** 3
        rect = self.image.get_rect(
            midbottom=(int(W * self.x), PORTRAIT_Y + int(80 * (1 - ease)))
        )
        self._aura(screen, rect)
        if self.shift < 1.0:
            faded = self.image.copy()
            faded.set_alpha(int(255 * ease))
            screen.blit(faded, rect)
        else:
            screen.blit(self.image, rect)

    def _aura(self, screen, rect):
        """Мягкое свечение вокруг фигуры, чтобы персонаж читался на фоне."""
        if self.aura is None:
            self.aura = pygame.Surface((rect.width + 200, rect.height + 140), pygame.SRCALPHA)
            for i in range(7, 0, -1):
                radius = int(rect.width * 0.55 + i * 16)
                pygame.draw.ellipse(
                    self.aura, (120, 170, 255, 6 + i * 2),
                    (self.aura.get_width() // 2 - radius, self.aura.get_height() // 2 - radius,
                     radius * 2, radius * 2))
        screen.blit(self.aura, (rect.x - 100, rect.y - 70))



class GuestStrip:
    """Кто пришёл на стрим: маленькие портреты с подписями справа внизу."""

    def __init__(self, fonts):
        self.fonts = fonts
        self.cache = {}

    def _thumb(self, key):
        if key in self.cache:
            return self.cache[key]
        path = ASSETS / "characters" / f"{key}_neutral.png"
        image = pygame.image.load(str(path)).convert_alpha() if path.exists() else None
        if image:
            ratio = GUEST_H / image.get_height()
            image = pygame.transform.smoothscale(
                image, (int(image.get_width() * ratio), GUEST_H)
            )
        self.cache[key] = image
        return image

    def draw(self, screen, keys, labels):
        if not keys:
            return
        thumbs = [self._thumb(k) for k in keys if self._thumb(k)]
        if not thumbs:
            return
        total = sum(t.get_width() for t in thumbs) + GUEST_GAP * (len(thumbs) - 1)
        x = W - 40 - total
        for thumb, key in zip(thumbs, [k for k in keys if self._thumb(k)]):
            bottom = H - 30
            screen.blit(thumb, (x, bottom - thumb.get_height()))
            name = self.fonts["hud"].render(labels.get(key, key.upper()), True, DIM)
            chk = name.get_rect(center=(x + thumb.get_width() // 2, bottom - 12))
            shade = pygame.Surface((name.get_width() + 12, name.get_height() + 4), pygame.SRCALPHA)
            shade.fill((6, 9, 18, 130))
            screen.blit(shade, (chk.x - 6, chk.y - 2))
            screen.blit(name, chk)
            x += thumb.get_width() + GUEST_GAP


def draw_narration(screen, font, text, rect, progress):
    """Текст без рамки, но на своей подложке, чтобы отличался от реплики."""
    shade = pygame.Surface(rect.size, pygame.SRCALPHA)
    shade.fill((5, 8, 18, 165))
    screen.blit(shade, rect.topleft)
    pygame.draw.line(screen, (60, 80, 120), (rect.x, rect.y),
                     (rect.x + rect.width, rect.y), 2)

    y = rect.y + 16
    for line in wrap_text(font, text[:progress], rect.width - 48):
        if line:
            screen.blit(font.render(line, True, NARRATIVE), (rect.x + 24, y))
        y += STORY_LINE_HEIGHT


def draw_dialog(screen, fonts, speaker_key, text, rect, progress):
    pygame.draw.rect(screen, (8, 11, 24), rect, border_radius=18)
    pygame.draw.rect(screen, PANEL_EDGE, rect, 2, border_radius=18)

    character = CHARACTERS[speaker_key]
    if character["name"]:
        name = fonts["name"].render(character["name"], True, character["color"])
        screen.blit(name, (rect.x + 32, rect.y + 16))

    y = rect.y + 58
    for line in wrap_text(fonts["text"], text[:progress], rect.width - 64):
        if line:
            screen.blit(fonts["text"].render(line, True, TEXT), (rect.x + 32, y))
        y += LINE_HEIGHT


class ChoiceButton:
    """Кнопка выбора: слева, ширина по тексту, мягкая подложка."""

    def __init__(self, index, label, target, effects, font, top_y):
        self.label = f"{index + 1}. {label}"
        self.target = target
        self.effects = effects
        self.font = font
        width = min(CHOICE_W_MAX, font.size(self.label)[0] + 52)
        self.rect = pygame.Rect(CHOICE_X, top_y + index * CHOICE_STEP, width, CHOICE_H)
        self.appear = 0.0

    def update(self, dt):
        if self.appear < 1.0:
            self.appear = min(1.0, self.appear + FADE_SPEED * dt)

    def draw(self, screen, mouse_pos):
        hovered = self.rect.collidepoint(mouse_pos)
        offset = int(30 * (1 - self.appear))
        rect = self.rect.move(0, offset)

        plate = pygame.Surface(rect.size, pygame.SRCALPHA)
        plate.fill((10, 15, 30, 190) if hovered else (6, 9, 18, 150))
        screen.blit(plate, rect.topleft)
        if hovered:
            pygame.draw.rect(screen, ACCENT, rect, 2, border_radius=10)
            pygame.draw.circle(screen, ACCENT, (rect.x - 14, rect.centery), 6)

        text = self.font.render(self.label, True, TEXT if hovered else NARRATIVE)
        if self.appear < 1.0:
            text.set_alpha(int(255 * self.appear))
        screen.blit(text, (rect.x + 20, rect.y + (CHOICE_H - text.get_height()) // 2))

    def clicked(self, mouse_pos):
        return self.rect.collidepoint(mouse_pos)


class Slider:
    def __init__(self, label, value, rect):
        self.label = label
        self.value = value
        self.rect = rect

    def hit(self, mouse_pos):
        return self.rect.inflate(0, 40).collidepoint(mouse_pos)

    def set_from_mouse(self, mouse_pos):
        ratio = (mouse_pos[0] - self.rect.x) / self.rect.width
        self.value = min(1.0, max(0.0, ratio))

    def draw(self, screen, fonts):
        screen.blit(fonts["hud"].render(self.label, True, DIM), (self.rect.x, self.rect.y - 48))
        pygame.draw.rect(screen, PANEL_EDGE, self.rect, border_radius=8)
        filled = self.rect.copy()
        filled.width = max(1, int(self.rect.width * self.value))
        pygame.draw.rect(screen, ACCENT, filled, border_radius=8)
        pygame.draw.circle(screen, TEXT, (self.rect.x + filled.width, self.rect.centery), 16)


def draw_hud(screen, fonts, day, total_days, live):
    screen.blit(fonts["hud"].render(f"ДЕНЬ {day} / {total_days}", True, TEXT), (60, 42))
    if live:
        label = fonts["hud"].render("СИГНАЛ", True, (255, 70, 90))
        screen.blit(label, (W - 220, 42))
        pygame.draw.circle(screen, (255, 70, 90), (W - 60, 56), 11)


def draw_hint(screen, fonts, text, y):
    line = fonts["choice"].render(text, True, DIM)
    screen.blit(line, (W // 2 - line.get_width() // 2, y))
