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


# --- SNAKE DESIGN ---

def draw_snake_segment(surface, x, y, cell_size, is_head=False):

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
        pygame.draw.circle(
            surface,
            (80, 100, 90),
            (px + 17, py + 9),
            2
        )

        pygame.draw.circle(
            surface,
            (80, 100, 90),
            (px + 17, py + 17),
            2
        )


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
