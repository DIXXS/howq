"""Раскладка сцены: персонаж слева, диалог снизу во всю ширину.

Правила:
  * персонаж стоит слева и не перекрывает ни текст, ни выбор;
  * выбор идёт по левому верхнему углу, но уже персонажа не задевает,
    потому что персонаж сдвинут к левому краю под текст;
  * диалог - широкая невысокая полоса у нижнего края.
"""

import pygame

from config import (
    CHOICE_H,
    CHOICE_STEP,
    CHOICE_W_MAX,
    CHOICE_X,
    DIALOG_RECT,
    NARRATIVE,
    PORTRAIT_H,
    PORTRAIT_Y,
    STORY_RECT,
    TEXT,
    W,
)


class SceneLayout:
    """Единая точка, где считается геометрия кадра."""

    def __init__(self, fonts):
        self.fonts = fonts
        self.dialog_rect = pygame.Rect(DIALOG_RECT)
        self.story_rect = pygame.Rect(STORY_RECT)

    def portrait_rect(self, pos_x):
        """Персонаж слева, стоит на нижней линии, частично за диалогом."""
        return pygame.Rect(int(W * pos_x) - 260, PORTRAIT_Y - PORTRAIT_H, 520, PORTRAIT_H)

    def choice_rects(self, labels, top_y):
        rects = []
        for i, label in enumerate(labels):
            width = min(CHOICE_W_MAX, self.fonts["choice"].size(label)[0] + 52)
            rects.append(
                pygame.Rect(CHOICE_X, top_y + i * CHOICE_STEP, width, CHOICE_H)
            )
        return rects


def draw_dialog_wide(screen, fonts, speaker_key, text, rect, progress, speaker_color, speaker_name, reserve=0):
    """Широкая полоса снизу. reserve - сколько справа освободить под персонажа."""
    plate = pygame.Surface((rect.width, rect.height + 60), pygame.SRCALPHA)
    for i in range(rect.height + 60):
        alpha = min(245, int(150 + i * 1.6))
        pygame.draw.line(plate, (6, 9, 18, alpha), (0, i), (rect.width, i))
    screen.blit(plate, (rect.x, rect.y))
    pygame.draw.line(screen, (70, 95, 150), rect.topleft, rect.topright, 2)

    if speaker_name:
        name = fonts["name"].render(speaker_name, True, speaker_color)
        screen.blit(name, (rect.x + 36, rect.y + 16))

    text_width = rect.width - 72 - reserve
    y = rect.y + 52
    for line in _wrap(fonts["text"], text[:progress], text_width):
        if line:
            screen.blit(fonts["text"].render(line, True, TEXT), (rect.x + 36, y))
        y += 38


def draw_narration_wide(screen, font, text, rect, progress, reserve=0):
    """Повествование: та же полоса, другим фоном, с местом под персонажа."""
    plate = pygame.Surface((rect.width, rect.height + 60), pygame.SRCALPHA)
    for i in range(rect.height + 60):
        alpha = min(235, int(140 + i * 1.5))
        pygame.draw.line(plate, (12, 17, 32, alpha), (0, i), (rect.width, i))
    screen.blit(plate, (rect.x, rect.y))
    pygame.draw.line(screen, (90, 120, 170), rect.topleft, rect.topright, 2)

    text_width = rect.width - 72 - reserve
    y = rect.y + 16
    for line in _wrap(font, text[:progress], text_width):
        if line:
            screen.blit(font.render(line, True, NARRATIVE), (rect.x + 36, y))
        y += 38


def _wrap(font, text, max_width):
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
