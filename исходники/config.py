"""Константы оформления: цвета, разрешение, шрифты и раскладка.

Холст рисуется в 1920x1080, окно открывается в 1600x900 и масштабируется
с сохранением пропорций. Все размеры ниже в координатах холста.
"""

SCREEN_W, SCREEN_H = 1600, 900
W, H = 1920, 1080

FPS = 60

BG_TOP = (18, 22, 42)
BG_BOTTOM = (38, 52, 88)
SNOW = (232, 240, 255)
TEXT = (238, 244, 255)
DIM = (150, 165, 195)
ACCENT = (255, 120, 170)
PANEL = (10, 14, 30)
PANEL_EDGE = (70, 95, 150)
LIVE = (255, 70, 90)
NARRATIVE = (208, 218, 238)

# Шрифты в пикселях холста
NAME_SIZE = 24
TEXT_SIZE = 28
NARRATIVE_SIZE = 27
CHOICE_SIZE = 26
HUD_SIZE = 24
TITLE_SIZE = 96
SUB_SIZE = 30

# Рамка диалога: нижняя полоса, не на всю ширину
DIALOG_X = 0
DIALOG_W = 1920
DIALOG_TOP = 830
DIALOG_BOTTOM = 1040
DIALOG_RECT = (DIALOG_X, DIALOG_TOP, DIALOG_W, DIALOG_BOTTOM - DIALOG_TOP)

# Повествование: та же ширина, что и реплика, но с другим фоном
STORY_RECT = (0, 830, 1920, 210)
STORY_LINE_HEIGHT = 38

# Кнопки выбора: слева сверху, чтобы не закрывать персонажа справа
CHOICE_X = 760
CHOICE_FIRST_Y = 150
CHOICE_W_MAX = 620
CHOICE_H = 56
CHOICE_STEP = 68
CHOICE_INDENT = 0

LINE_HEIGHT = 40

POSITIONS = {
    "left": 0.74,
    "center": 0.74,
    "right": 0.74,
}
PORTRAIT_Y = 1040
PORTRAIT_H = 980

# Гости стрима: маленькие портреты в ряд справа внизу
GUEST_H = 300
GUEST_GAP = 18

# Эффекты
FADE_SPEED = 3.4
SLIDE_SPEED = 2.2
TYPE_SPEED = 36
SNOW_ALPHA = 150
