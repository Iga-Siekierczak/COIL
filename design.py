import pygame
import math

# --- PASTEL CUTE COLOR PALETTE ---

BG_COLOR = (255, 242, 247)
CARD_COLOR = (255, 250, 252)
GRID_COLOR = (248, 225, 237)

TEXT_CREAM = (105, 78, 99)
TEXT_MUTED = (165, 135, 155)

ACCENT_SAGE = (174, 222, 195)
ACCENT_HONEY = (238, 190, 210)
ACCENT_CORAL = (245, 165, 180)

BUTTON_IDLE = (235, 218, 234)
BUTTON_HOVER = (248, 195, 216)

SNAKE_HEAD = (111, 190, 151)
SNAKE_BODY = (164, 220, 184)

FOOD_COLOR = (245, 125, 150)

OBSTACLE_COLOR = (210, 190, 220)
OBSTACLE_HIGHLIGHT = (240, 220, 240)
OBSTACLE_BORDER = (185, 155, 200)
OBSTACLE_MOSS = (160, 205, 165)

# Supporting pastel UI tokens for lobby & gameplay
SNAKE_EYE = (80, 100, 90)
TITLE_COLOR = (218, 102, 134)
BORDER_COLOR = (228, 200, 218)
PANEL_COLOR = (252, 240, 246)
ROW_FIRST_BG = (255, 244, 248)
ROW_EMPTY_BG = (248, 236, 243)
START_HOVER = (245, 140, 162)
MUSIC_ON_HOVER = (158, 212, 182)
SELECTED_DESC = (88, 115, 98)
FIREFLY_COLOR = (245, 165, 180)
CROWN_COLOR = (232, 178, 86)
OVERLAY_COLOR = (255, 242, 247, 210)

RANK_COLORS = [
    CROWN_COLOR,         # #1 Warm gold
    (150, 140, 165),     # #2 Soft lilac silver
    (198, 126, 106),     # #3 Soft rose bronze
    TEXT_MUTED,          # #4
    TEXT_MUTED,          # #5
]

MODE_COLORS = {
    "Easy": (82, 156, 118),
    "Medium": (188, 118, 152),
    "Hard": (218, 92, 118),
}


# --- UI & BOARD HELPERS ---

def draw_rounded_rect(surface, color, rect, radius=14, border_color=None, border_width=0):
    """Helper function to draw a rounded rectangle with an optional border."""
    pygame.draw.rect(surface, color, rect, border_radius=radius)
    if border_color and border_width > 0:
        pygame.draw.rect(surface, border_color, rect, width=border_width, border_radius=radius)


def draw_board_background(surface, width, height, cell_size):
    """Fills the game board background and draws subtle pastel grid lines."""
    surface.fill(BG_COLOR)
    for x in range(0, width, cell_size):
        pygame.draw.line(surface, GRID_COLOR, (x, 0), (x, height))
    for y in range(0, height, cell_size):
        pygame.draw.line(surface, GRID_COLOR, (0, y), (width, y))


def draw_cosy_snake_art(surface, center_x, y):
    """Draws a small, cute animated snake below the game title."""
    t = pygame.time.get_ticks() * 0.004
    segments = 7
    for i in range(segments - 1, -1, -1):
        offset_x = (i - segments / 2) * 18
        offset_y = math.sin(t + i * 0.6) * 4
        pos = (int(center_x - offset_x), int(y + offset_y))
        radius = 11 if i == 0 else max(6, 10 - i * 0.5)
        if i == 0:
            color = SNAKE_HEAD
        else:
            color = SNAKE_BODY if i % 2 == 1 else ACCENT_SAGE
        pygame.draw.circle(surface, color, pos, int(radius))

        # Eyes on the snake's head (i == 0)
        if i == 0:
            pygame.draw.circle(surface, SNAKE_EYE, (pos[0] + 4, pos[1] - 3), 2)
            pygame.draw.circle(surface, SNAKE_EYE, (pos[0] + 4, pos[1] + 3), 2)


# --- OBSTACLE DESIGN ---

def draw_obstacle(surface, cell_x, cell_y, cell_size):
    """Draws a cosy pastel garden stone obstacle tile."""
    px = cell_x * cell_size
    py = cell_y * cell_size

    stone_rect = pygame.Rect(px + 2, py + 2, cell_size - 4, cell_size - 4)
    pygame.draw.rect(surface, OBSTACLE_COLOR, stone_rect, border_radius=6)
    pygame.draw.rect(surface, OBSTACLE_BORDER, stone_rect, width=2, border_radius=6)

    # Subtle top bevel highlight
    hi_rect = pygame.Rect(px + 5, py + 5, cell_size - 12, 4)
    pygame.draw.rect(surface, OBSTACLE_HIGHLIGHT, hi_rect, border_radius=2)

    # Deterministic tiny moss fleck on some tiles for organic garden texture
    if (cell_x * 7 + cell_y * 13) % 3 == 0:
        pygame.draw.circle(surface, OBSTACLE_MOSS, (px + cell_size - 7, py + cell_size - 7), 2)


# --- SNAKE DESIGN ---

def draw_snake_segment(surface, x, y, cell_size, is_head=False, direction=(1, 0)):

    px = x * cell_size
    py = y * cell_size

    rect = pygame.Rect(
        px + 2,
        py + 2,
        cell_size - 4,
        cell_size - 4
    )

    color = SNAKE_HEAD if is_head else SNAKE_BODY

    pygame.draw.rect(
        surface,
        color,
        rect,
        border_radius=8
    )

    if is_head:
        dx, dy = direction
        if dx == 1:
            eyes = [(px + cell_size - 8, py + 9), (px + cell_size - 8, py + cell_size - 8)]
        elif dx == -1:
            eyes = [(px + 8, py + 9), (px + 8, py + cell_size - 8)]
        elif dy == -1:
            eyes = [(px + 9, py + 8), (px + cell_size - 8, py + 8)]
        else:
            eyes = [(px + 9, py + cell_size - 8), (px + cell_size - 8, py + cell_size - 8)]

        for eye_pos in eyes:
            pygame.draw.circle(surface, SNAKE_EYE, eye_pos, 2)


# --- STRAWBERRY FOOD DESIGN ---

def draw_food(surface, x, y, cell_size):

    center_x = x * cell_size + cell_size // 2
    center_y = y * cell_size + cell_size // 2

    pygame.draw.circle(
        surface,
        FOOD_COLOR,
        (center_x, center_y),
        cell_size // 2 - 3
    )

    # Strawberry seeds
    for dx, dy in [(-4, -3), (4, -3), (0, 3)]:
        pygame.draw.circle(
            surface,
            (255, 235, 190),
            (center_x + dx, center_y + dy),
            1
        )

    # Green leaf
    pygame.draw.line(
        surface,
        (110, 175, 125),
        (center_x, center_y - 7),
        (center_x - 4, center_y - 11),
        2
    )

    pygame.draw.line(
        surface,
        (110, 175, 125),
        (center_x, center_y - 7),
        (center_x + 4, center_y - 11),
        2
    )
