"""Точка входа: окно, главный цикл, экраны, настройки и эффекты."""

import math
import sys
from pathlib import Path

import pygame

import scene
import ui
from config import (
    BG_TOP,
    CHOICE_FIRST_Y,
    CHOICE_SIZE,
    DIALOG_RECT,
    FADE_SPEED,
    FPS,
    HUD_SIZE,
    NAME_SIZE,
    NARRATIVE_SIZE,
    SCREEN_H,
    SCREEN_W,
    STORY_RECT,
    SUB_SIZE,
    TEXT,
    TEXT_SIZE,
    TITLE_SIZE,
    TYPE_SPEED,
    H,
    W,
)
from story import CHARACTERS, GUEST_NAMES, SCRIPT, START_NODE, TOTAL_DAYS
from story_logic import StoryState

TITLE = "Последняя неделя · Last 7 Days"

FONT_REGULAR = r"C:\Windows\Fonts\segoeui.ttf"
FONT_BOLD = r"C:\Windows\Fonts\segoeuib.ttf"


def make_font(size, bold=False):
    """Шрифт из файла: SysFont отдаёт Light-начертание, кириллица мылится."""
    path = FONT_BOLD if bold else FONT_REGULAR
    if Path(path).exists():
        return pygame.font.Font(path, size)
    return pygame.font.SysFont("arial", size, bold=bold)


def load_fonts():
    return {
        "name": make_font(NAME_SIZE, bold=True),
        "text": make_font(TEXT_SIZE),
        "choice": make_font(CHOICE_SIZE),
        "hud": make_font(HUD_SIZE),
        "title": make_font(TITLE_SIZE, bold=True),
        "sub": make_font(SUB_SIZE),
    }


class MenuButton:
    """Пункт меню с мягкой подложкой."""

    def __init__(self, rect, label, action, font):
        self.rect = rect
        self.label = label
        self.action = action
        self.font = font

    def draw(self, screen, mouse_pos):
        hovered = self.rect.collidepoint(mouse_pos)
        plate = pygame.Surface(self.rect.size, pygame.SRCALPHA)
        plate.fill((16, 24, 46, 210) if hovered else (8, 12, 26, 150))
        screen.blit(plate, self.rect.topleft)
        if hovered:
            pygame.draw.rect(screen, ui.ACCENT, self.rect, 2, border_radius=12)
        text = self.font.render(self.label, True, TEXT if hovered else ui.NARRATIVE)
        screen.blit(text, (self.rect.centerx - text.get_width() // 2,
                           self.rect.centery - text.get_height() // 2))

    def clicked(self, pos):
        return self.rect.collidepoint(pos)


class Game:
    """Состояния: меню → сюжет → финал, плюс настройки."""

    def __init__(self):
        pygame.init()
        self.screen = pygame.display.set_mode(
            (SCREEN_W, SCREEN_H), pygame.SCALED | pygame.RESIZABLE
        )
        pygame.display.set_caption(TITLE)
        self.canvas = pygame.Surface((W, H)).convert()
        self.clock = pygame.time.Clock()
        self.fonts = load_fonts()
        self.snow = ui.Snowfall()
        self.guest_strip = ui.GuestStrip(load_fonts())
        self.dialog_rect = pygame.Rect(DIALOG_RECT)
        self.story_rect = pygame.Rect(STORY_RECT)

        self.sliders = [
            ui.Slider("РАЗМЕР ТЕКСТА", 0.5, pygame.Rect(W // 2 - 400, 460, 800, 20)),
            ui.Slider("ЯРКОСТЬ", 0.5, pygame.Rect(W // 2 - 400, 640, 800, 20)),
        ]
        self.dragging = None

        self.story = StoryState(SCRIPT, START_NODE)
        self.state = "title"
        self.buttons = []
        self.portrait = None
        self.background = None
        self.background_name = None
        self.fade = 0.0
        self.typed = 0.0
        self.time = 0.0
        self._text_font = None
        self._text_scale = None

    # --- шрифт, который реагирует на ползунок ---

    def text_scale(self):
        return 0.75 + 0.6 * self.sliders[0].value

    def dialogue_font(self):
        """Шрифт реплики: пересоздаётся только при сдвиге ползунка."""
        scale = self.text_scale()
        if self._text_font is None or abs(scale - self._text_scale) > 0.01:
            self._text_scale = scale
            self._text_font = make_font(max(16, int(TEXT_SIZE * scale)))
        return self._text_font

    def narration_font(self):
        return make_font(max(14, int(NARRATIVE_SIZE * (0.85 + 0.35 * self.sliders[0].value))))

    # --- переходы ---

    def start_game(self):
        self.story = StoryState(SCRIPT, START_NODE)
        self.state = "play"
        self.rebuild(instant=True)

    def choose(self, button):
        self.story.apply(button.effects)
        if self.story.go(button.target):
            self.rebuild()

    def advance(self):
        """Листает повествовательный узел (без выбора)."""
        if not self.is_typed_out():
            self.finish_typing()
            return
        if self.story.advance():
            self.rebuild()

    def rebuild(self, instant=False):
        node = self.story.node()
        self.buttons = [
            ui.ChoiceButton(i, label, target, rest[0] if rest else [],
                            self.fonts["choice"], CHOICE_FIRST_Y)
            for i, (label, target, *rest) in enumerate(node["choices"])
        ]

        speaker = node["speaker"]
        hero = speaker if CHARACTERS[speaker]["gift"] else "yuki"
        position = node.get("position", "center")
        if self.portrait is None:
            self.portrait = ui.Portrait(hero)
            self.portrait.set(hero, position, node.get('emotion', 'neutral'))
            if instant:
                self.portrait.shift = 1.0
        else:
            self.portrait.set(hero, position, node.get('emotion', 'neutral'))

        bg_name = node.get("background", "room")
        if bg_name != self.background_name:
            self.background_name = bg_name
            self.background = ui.load_background(bg_name)
            if not instant:
                self.fade = 1.0

        self.typed = 0.0 if not instant else 999
        if self.story.is_ending():
            self.state = "ending"

    # --- текст ---

    def full_text(self):
        return self.story.text()

    def is_typed_out(self):
        return int(self.typed) >= len(self.full_text())

    def finish_typing(self):
        self.typed = len(self.full_text())

    # --- отрисовка ---

    def menu_items(self):
        """Пункты меню: подпись и действие. Пересобираются каждый кадр для наведения."""
        if getattr(self, '_menu', None) is None:
            font = self.fonts["choice"]
            specs = [("Начать игру", "start"), ("Настройки", "settings"), ("Выход", "quit")]
            y = 520
            items = []
            for label, action in specs:
                width = max(360, font.size(label)[0] + 120)
                rect = pygame.Rect(W // 2 - width // 2, y, width, 74)
                items.append((rect, label, action, font))
                y += 92
            self._menu = items
        return [MenuButton(*item) for item in self._menu]

    def draw_title(self):
        pulse = 1.0 + 0.012 * math.sin(self.time * 2.2)
        title = self.fonts["title"].render("ПОСЛЕДНЯЯ НЕДЕЛЯ", True, TEXT)
        title = pygame.transform.smoothscale(
            title, (int(title.get_width() * pulse), int(title.get_height() * pulse))
        )
        self.canvas.blit(title, (W // 2 - title.get_width() // 2, 250))

        subtitle = self.fonts["sub"].render(
            "семь дней, один стрим и комета, которой всё равно", True, ui.ACCENT
        )
        self.canvas.blit(subtitle, (W // 2 - subtitle.get_width() // 2, 370))

        self.snow.update(1 / FPS)
        self.snow.draw(self.canvas)

        for item in self.menu_items():
            item.draw(self.canvas, self.mouse_pos())


    def settings_buttons(self):
        """Кнопки на экране настроек: назад и выход из игры."""
        font = self.fonts["choice"]
        if getattr(self, "_settings_buttons", None) is None:
            items = []
            for i, (label, action) in enumerate((("Назад", "back"),)):
                width = max(340, font.size(label)[0] + 100)
                rect = pygame.Rect(W // 2 - width // 2, 880, width, 72)
                items.append((rect, label, action, font))
            self._settings_buttons = items
        return [MenuButton(*item) for item in self._settings_buttons]

    def draw_settings(self):
        self.canvas.blit(ui.load_background("menu"), (0, 0))
        self.snow.draw(self.canvas)
        veil = pygame.Surface((W, H))
        veil.fill(BG_TOP)
        veil.set_alpha(160)
        self.canvas.blit(veil, (0, 0))

        heading = self.fonts["title"].render("НАСТРОЙКИ", True, TEXT)
        self.canvas.blit(heading, (W // 2 - heading.get_width() // 2, 200))
        for slider in self.sliders:
            slider.draw(self.canvas, self.fonts)
        sample = self.dialogue_font().render(
            "Так будет выглядеть текст в диалоге", True, TEXT
        )
        self.canvas.blit(sample, (W // 2 - sample.get_width() // 2, 760))
        for item in self.settings_buttons():
            item.draw(self.canvas, self.mouse_pos())

    def gathered_guests(self, node):
        """Кто пришёл: накапливаем приглашённых за всё прохождение."""
        roster = []
        for flag, key in (("sakura_in", "sakura"), ("kaito_in", "kaito")):
            if self.story.value(flag):
                roster.append(key)
        for key in node.get("guests") or []:
            if key not in roster:
                roster.append(key)
        return roster

    def portrait_reserve(self):
        """Сколько места справа занимает персонаж, чтобы текст не заезжал под него."""
        if not hasattr(self, "_reserve"):
            self._reserve = int(W * 0.34)
        return self._reserve

    def draw_scene(self):
        node = self.story.node()
        self.canvas.blit(self.background, (0, 0))
        self.snow.draw(self.canvas)

        if self.portrait:
            self.portrait.draw(self.canvas)

        ui.draw_hud(self.canvas, self.fonts, node["day"], TOTAL_DAYS, node.get("live", False))

        if node.get("narration"):
            scene.draw_narration_wide(self.canvas, self.narration_font(),
                                      self.full_text(), self.story_rect, int(self.typed),
                                      reserve=self.portrait_reserve())
        else:
            speaker = node["speaker"]
            character = CHARACTERS[speaker]
            fonts = dict(self.fonts)
            fonts["text"] = self.dialogue_font()
            scene.draw_dialog_wide(self.canvas, fonts, speaker, self.full_text(),
                                   self.dialog_rect, int(self.typed),
                                   character["color"], character["name"],
                                   reserve=self.portrait_reserve())

        if self.state == "ending":
            ui.draw_hint(self.canvas, self.fonts,
                         "Enter или клик - в меню", H - 96)
        elif self.is_typed_out():
            mouse_pos = self.mouse_pos()
            for button in self.buttons:
                button.draw(self.canvas, mouse_pos)

        guests = self.gathered_guests(node)
        if guests:
            self.guest_strip.draw(self.canvas, guests, GUEST_NAMES)

        if self.fade > 0:
            veil = pygame.Surface((W, H))
            veil.fill(BG_TOP)
            veil.set_alpha(int(255 * self.fade))
            self.canvas.blit(veil, (0, 0))

    # --- ввод ---

    def to_canvas(self, pos):
        """Окно масштабируется — клик переводим в координаты холста."""
        sw, sh = self.screen.get_size()
        scale = min(sw / W, sh / H)
        nw, nh = W * scale, H * scale
        ox, oy = (sw - nw) / 2, (sh - nh) / 2
        return (int((pos[0] - ox) / scale), int((pos[1] - oy) / scale))

    def mouse_pos(self):
        return self.to_canvas(pygame.mouse.get_pos())

    def press_choice(self, index):
        if self.state != "play" or not self.is_typed_out():
            return
        if index < len(self.buttons):
            self.choose(self.buttons[index])

    def handle_play_key(self, key):
        if key == pygame.K_ESCAPE or self.state == "ending" and key in (pygame.K_RETURN, pygame.K_SPACE, pygame.K_ESCAPE):
            self.state = "title"
        elif key in (pygame.K_SPACE, pygame.K_RETURN) and not self.is_typed_out():
            self.finish_typing()
        elif key in (pygame.K_RETURN, pygame.K_SPACE) and self.story.is_narration():
            self.advance()
        elif pygame.K_1 <= key <= pygame.K_9:
            self.press_choice(key - pygame.K_1)

    def handle_settings_mouse(self, pressed):
        if pressed:
            for slider in self.sliders:
                if slider.hit(self.mouse_pos()):
                    self.dragging = slider
                    slider.set_from_mouse(self.mouse_pos())
        else:
            self.dragging = None

    def handle_event(self, event):
        if event.type == pygame.QUIT:
            pygame.quit()
            sys.exit()

        if event.type == pygame.KEYDOWN:
            if self.state == "title":
                if event.key in (pygame.K_RETURN, pygame.K_SPACE):
                    self.start_game()
                elif event.key == pygame.K_s:
                    self.state = "settings"
                elif event.key == pygame.K_ESCAPE:
                    pygame.quit()
                    sys.exit()
            elif self.state == "settings":
                if event.key == pygame.K_ESCAPE:
                    self.state = "title"
            else:
                self.handle_play_key(event.key)

        if event.type in (pygame.MOUSEBUTTONDOWN, pygame.MOUSEBUTTONUP):
            pressed = event.type == pygame.MOUSEBUTTONDOWN
            if self.state == "title" and pressed:
                click = self.to_canvas(event.pos)
                for item in self.menu_items():
                    if item.clicked(click):
                        if item.action == "start":
                            self.start_game()
                        elif item.action == "settings":
                            self.state = "settings"
                        else:
                            pygame.quit()
                            sys.exit()
                        break
            elif self.state == "settings":
                click = self.to_canvas(event.pos)
                hit = False
                for item in self.settings_buttons():
                    if item.clicked(click):
                        hit = True
                        if item.action == "back":
                            self.state = "title"
                        else:
                            pygame.quit()
                            sys.exit()
                        break
                if not hit:
                    self.handle_settings_mouse(pressed)
            elif self.state == "ending" and pressed:
                self.state = "title"
            elif self.state == "play" and pressed:
                if not self.is_typed_out():
                    self.finish_typing()
                elif self.story.is_narration():
                    self.advance()
                else:
                    click = self.to_canvas(event.pos)
                    for button in self.buttons:
                        if button.clicked(click):
                            self.choose(button)
                            break

    # --- цикл ---

    def update(self, dt):
        self.time += dt
        if self.fade > 0:
            self.fade = max(0.0, self.fade - FADE_SPEED * dt)
        if self.state in ("title", "settings"):
            self.snow.update(dt)
        if self.state in ("play", "ending"):
            if self.portrait:
                self.portrait.update(dt)
            if not self.is_typed_out():
                self.typed = min(len(self.full_text()), self.typed + TYPE_SPEED * dt)
            for button in self.buttons:
                button.update(dt)

    def present(self):
        """Масштаб с сохранением пропорций и чёрными полями по краям."""
        sw, sh = self.screen.get_size()
        scale = min(sw / W, sh / H)
        nw, nh = int(W * scale), int(H * scale)
        if nw <= 0 or nh <= 0:
            return
        self.screen.fill((0, 0, 0))
        scaled = pygame.transform.smoothscale(self.canvas, (nw, nh))
        self.screen.blit(scaled, ((sw - nw) // 2, (sh - nh) // 2))
        pygame.display.flip()

    def run(self):
        while True:
            dt = self.clock.tick(FPS) / 1000
            for event in pygame.event.get():
                self.handle_event(event)

            if self.dragging and pygame.mouse.get_pressed()[0]:
                self.dragging.set_from_mouse(self.mouse_pos())

            self.update(dt)

            if self.state == "title":
                self.canvas.blit(ui.load_background("menu"), (0, 0))
                self.draw_title()
            elif self.state == "settings":
                self.draw_settings()
            else:
                self.draw_scene()

            self.apply_brightness()
            self.present()

    def apply_brightness(self):
        strength = 0.35 + 0.65 * self.sliders[1].value
        if strength < 0.99:
            veil = pygame.Surface((W, H))
            veil.fill(BG_TOP)
            veil.set_alpha(int((1 - strength) * 210))
            self.canvas.blit(veil, (0, 0))


def main():
    try:
        Game().run()
    except (pygame.error, OSError) as error:
        print(f"Не удалось запустить игру: {error}")
        print("Проверьте, что установлен pygame: pip install pygame")
        sys.exit(1)


if __name__ == "__main__":
    main()
