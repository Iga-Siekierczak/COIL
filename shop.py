"""
Cozy Snake — Snake Shop

Adds a strawberry wallet, snake skins, hats and garden themes.
The lobby opens the shop (Shop button or S key) and calls connect_to_game()
once, so the game draws the equipped cosmetics without changing game.py.
"""

import pygame
import sys
import os
import json
import math
from design import (
    BG_COLOR,
    CARD_COLOR,
    GRID_COLOR,
    TEXT_CREAM,
    TEXT_MUTED,
    ACCENT_SAGE,
    ACCENT_HONEY,
    ACCENT_CORAL,
    BUTTON_IDLE,
    BUTTON_HOVER,
    SNAKE_HEAD,
    SNAKE_BODY,
    SNAKE_EYE,
    FOOD_COLOR,
    TITLE_COLOR,
    BORDER_COLOR,
    PANEL_COLOR,
    MUSIC_ON_HOVER,
    SELECTED_DESC,
    CROWN_COLOR,
    draw_rounded_rect,
    draw_board_background,
    draw_snake_segment,
)

# --- SHOP CONFIGURATION ---
SHOP_FILE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "shop_data.json")
FPS = 60

# Snake skins: head colour + body colours (the body cycles through the list)
SKINS = [
    {"id": "sage",      "name": "Sage",          "price": 0,  "head": SNAKE_HEAD,      "body": [SNAKE_BODY]},
    {"id": "peach",     "name": "Peach",         "price": 10, "head": (228, 142, 112), "body": [(248, 192, 168)]},
    {"id": "rose",      "name": "Rose",          "price": 15, "head": (214, 112, 144), "body": [(245, 178, 198)]},
    {"id": "lavender",  "name": "Lavender",      "price": 20, "head": (146, 124, 198), "body": [(202, 188, 234)]},
    {"id": "sky",       "name": "Sky",           "price": 25, "head": (104, 156, 208), "body": [(172, 206, 236)]},
    {"id": "honey",     "name": "Honey",         "price": 30, "head": (210, 162, 64),  "body": [(242, 210, 132)]},
    {"id": "bee",       "name": "Bumblebee",     "price": 40, "head": (105, 78, 99),   "body": [(242, 205, 110), (120, 94, 114)]},
    {"id": "candy",     "name": "Cotton Candy",  "price": 50, "head": (226, 128, 160), "body": [(248, 190, 210), (178, 208, 240)]},
    {"id": "mint_choc", "name": "Mint Choc",     "price": 60, "head": (96, 170, 140),  "body": [(180, 228, 204), (150, 112, 100)]},
    {"id": "rainbow",   "name": "Rainbow",       "price": 80, "head": None,            "body": None},
]

# Little hats drawn on the snake's head
HATS = [
    {"id": "none",   "name": "No Hat",       "price": 0},
    {"id": "bow",    "name": "Bow",          "price": 8},
    {"id": "leaf",   "name": "Leaf Sprout",  "price": 12},
    {"id": "flower", "name": "Flower Crown", "price": 25},
    {"id": "party",  "name": "Party Hat",    "price": 30},
    {"id": "beanie", "name": "Beanie",       "price": 40},
    {"id": "tophat", "name": "Top Hat",      "price": 55},
    {"id": "crown",  "name": "Crown",        "price": 75},
]

# Garden backgrounds: board colour, grid line colour, optional decoration
GARDENS = [
    {"id": "classic",  "name": "Classic",        "price": 0,  "bg": BG_COLOR,        "grid": GRID_COLOR,      "deco": None},
    {"id": "blossom",  "name": "Blossom",        "price": 20, "bg": (255, 236, 243), "grid": (245, 212, 226), "deco": "petals"},
    {"id": "meadow",   "name": "Mint Meadow",    "price": 30, "bg": (240, 250, 243), "grid": (214, 238, 222), "deco": "clover"},
    {"id": "lavender", "name": "Lavender Field", "price": 45, "bg": (246, 240, 252), "grid": (226, 214, 242), "deco": "buds"},
    {"id": "sunset",   "name": "Peach Sunset",   "price": 55, "bg": (255, 241, 231), "grid": (246, 220, 204), "deco": "sparkles"},
    {"id": "pond",     "name": "Sky Pond",       "price": 70, "bg": (237, 246, 252), "grid": (210, 229, 244), "deco": "lilies"},
]

CATEGORIES = [
    ("skin", "Snakes", SKINS),
    ("hat", "Hats", HATS),
    ("garden", "Gardens", GARDENS),
]

DEFAULT_DATA = {
    "berries": 0,
    "owned": {"skin": ["sage"], "hat": ["none"], "garden": ["classic"]},
    "equipped": {"skin": "sage", "hat": "none", "garden": "classic"},
}


# --- SAVE DATA (same JSON approach as high_scores.json) ---

def _items_for(category):
    for key, _, items in CATEGORIES:
        if key == category:
            return items
    return []


def _find_item(category, item_id):
    items = _items_for(category)
    for item in items:
        if item["id"] == item_id:
            return item
    return items[0]


def load_shop_data():
    """Loads berries, owned items and equipped items from disk (with safe defaults)."""
    data = json.loads(json.dumps(DEFAULT_DATA))
    if not os.path.exists(SHOP_FILE):
        return data
    try:
        with open(SHOP_FILE, "r", encoding="utf-8") as f:
            saved = json.load(f)
        if not isinstance(saved, dict):
            return data
        if isinstance(saved.get("berries"), int) and saved["berries"] >= 0:
            data["berries"] = saved["berries"]
        for key, _, items in CATEGORIES:
            valid_ids = {item["id"] for item in items}
            owned = saved.get("owned", {}).get(key, [])
            if isinstance(owned, list):
                data["owned"][key] = [items[0]["id"]] + [i for i in owned if i in valid_ids and i != items[0]["id"]]
            equipped = saved.get("equipped", {}).get(key)
            if equipped in data["owned"][key]:
                data["equipped"][key] = equipped
        return data
    except (OSError, json.JSONDecodeError, TypeError, ValueError, AttributeError):
        return data


def save_shop_data(data):
    """Writes the shop data back to disk."""
    try:
        with open(SHOP_FILE, "w", encoding="utf-8") as f:
            json.dump(data, f, indent=2)
    except OSError:
        pass


def add_berries(amount):
    """Adds strawberries earned in a round to the shop wallet. Returns the new total."""
    data = load_shop_data()
    if amount > 0:
        data["berries"] += int(amount)
        save_shop_data(data)
    return data["berries"]


def get_equipped_items():
    """Returns the equipped (skin, hat, garden) item dictionaries for the game loop."""
    data = load_shop_data()
    return (
        _find_item("skin", data["equipped"]["skin"]),
        _find_item("hat", data["equipped"]["hat"]),
        _find_item("garden", data["equipped"]["garden"]),
    )


# --- COSMETIC DRAWING (used by game.py and the shop previews) ---

def _skin_colors(skin, index):
    """Returns the colour of segment `index` (0 = head) for a skin."""
    if skin["id"] == "rainbow":
        color = pygame.Color(0, 0, 0)
        hue = (index * 32 + pygame.time.get_ticks() * 0.06) % 360
        color.hsla = (hue, 70, 64 if index else 54, 100)
        return (color.r, color.g, color.b)
    if index == 0:
        return skin["head"]
    body = skin["body"]
    return body[(index - 1) % len(body)]


def draw_skinned_segment(surface, x, y, cell_size, index, direction, skin):
    """Draws one snake segment in the equipped skin (matches design.draw_snake_segment)."""
    is_head = index == 0
    if skin["id"] == "sage":
        draw_snake_segment(surface, x, y, cell_size, is_head=is_head, direction=direction)
        return

    px = x * cell_size
    py = y * cell_size
    rect = pygame.Rect(px + 2, py + 2, cell_size - 4, cell_size - 4)
    pygame.draw.rect(surface, _skin_colors(skin, index), rect, border_radius=8)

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
        eye_col = (255, 250, 252) if skin["id"] == "bee" else SNAKE_EYE
        for eye_pos in eyes:
            pygame.draw.circle(surface, eye_col, eye_pos, 2)


def draw_hat(surface, x, y, cell_size, hat):
    """Draws the equipped hat on top of the snake head at grid cell (x, y)."""
    if hat["id"] == "none":
        return
    s = cell_size / 25.0  # Hats are designed for 25px cells and scale with the board
    cx = x * cell_size + cell_size // 2
    top = y * cell_size + 3

    def p(dx, dy):
        return (int(cx + dx * s), int(top + dy * s))

    if hat["id"] == "bow":
        pygame.draw.polygon(surface, ACCENT_CORAL, [p(0, 0), p(-8, -5), p(-8, 5)])
        pygame.draw.polygon(surface, ACCENT_CORAL, [p(0, 0), p(8, -5), p(8, 5)])
        pygame.draw.circle(surface, FOOD_COLOR, p(0, 0), max(2, int(2.5 * s)))
    elif hat["id"] == "leaf":
        pygame.draw.line(surface, (110, 175, 125), p(0, 1), p(0, -6), max(1, int(2 * s)))
        pygame.draw.ellipse(surface, (150, 210, 165), pygame.Rect(*p(-9, -10), int(9 * s), int(5 * s)))
        pygame.draw.ellipse(surface, (150, 210, 165), pygame.Rect(*p(0, -11), int(9 * s), int(5 * s)))
    elif hat["id"] == "flower":
        for fx, col in ((-7, ACCENT_CORAL), (0, CROWN_COLOR), (7, (200, 180, 235))):
            for k in range(5):
                ang = k * math.pi * 2 / 5
                pygame.draw.circle(surface, col, p(fx + math.cos(ang) * 2.4, -1 + math.sin(ang) * 2.4), max(1, int(2 * s)))
            pygame.draw.circle(surface, (255, 248, 225), p(fx, -1), max(1, int(1.2 * s)))
    elif hat["id"] == "party":
        pygame.draw.polygon(surface, (172, 206, 236), [p(-7, 2), p(7, 2), p(0, -15)])
        pygame.draw.line(surface, ACCENT_HONEY, p(-4, -4), p(4, -4), max(1, int(2 * s)))
        pygame.draw.circle(surface, FOOD_COLOR, p(0, -15), max(2, int(2.5 * s)))
    elif hat["id"] == "beanie":
        pygame.draw.circle(surface, ACCENT_CORAL, p(0, 1), int(8 * s), draw_top_left=True, draw_top_right=True)
        pygame.draw.rect(surface, (255, 236, 242), pygame.Rect(*p(-9, 0), int(18 * s), int(3 * s)), border_radius=2)
        pygame.draw.circle(surface, (255, 236, 242), p(0, -8), max(2, int(2.5 * s)))
    elif hat["id"] == "tophat":
        pygame.draw.rect(surface, TEXT_CREAM, pygame.Rect(*p(-9, 0), int(18 * s), int(3 * s)), border_radius=1)
        pygame.draw.rect(surface, TEXT_CREAM, pygame.Rect(*p(-5, -11), int(10 * s), int(11 * s)), border_radius=2)
        pygame.draw.rect(surface, ACCENT_CORAL, pygame.Rect(*p(-5, -4), int(10 * s), int(2 * s)))
    elif hat["id"] == "crown":
        pygame.draw.polygon(surface, CROWN_COLOR, [p(-8, 2), p(8, 2), p(8, -7), p(4, -3), p(0, -9), p(-4, -3), p(-8, -7)])
        pygame.draw.circle(surface, FOOD_COLOR, p(0, -9), max(1, int(1.6 * s)))


def draw_garden_background(surface, width, height, cell_size, garden):
    """Fills the board with the equipped garden (Classic uses the original background)."""
    if garden["id"] == "classic":
        draw_board_background(surface, width, height, cell_size)
        return

    surface.fill(garden["bg"])
    for x in range(0, width, cell_size):
        pygame.draw.line(surface, garden["grid"], (x, 0), (x, height))
    for y in range(0, height, cell_size):
        pygame.draw.line(surface, garden["grid"], (0, y), (width, y))

    # Deterministic sprinkle of tiny decorations, like the moss on garden stones
    for gx in range(0, width // cell_size + 1):
        for gy in range(0, height // cell_size + 1):
            if (gx * 7 + gy * 13) % 11 != 0:
                continue
            cx = gx * cell_size + cell_size // 2
            cy = gy * cell_size + cell_size // 2
            deco = garden["deco"]
            if deco == "petals":
                pygame.draw.ellipse(surface, (248, 196, 214), pygame.Rect(cx - 4, cy - 2, 8, 5))
            elif deco == "clover":
                for ox, oy in ((-2, -2), (2, -2), (0, 2)):
                    pygame.draw.circle(surface, (190, 226, 200), (cx + ox, cy + oy), 2)
            elif deco == "buds":
                pygame.draw.circle(surface, (214, 196, 238), (cx, cy - 2), 2)
                pygame.draw.circle(surface, (214, 196, 238), (cx, cy + 2), 2)
            elif deco == "sparkles":
                pygame.draw.line(surface, (246, 200, 170), (cx - 3, cy), (cx + 3, cy))
                pygame.draw.line(surface, (246, 200, 170), (cx, cy - 3), (cx, cy + 3))
            elif deco == "lilies":
                pygame.draw.circle(surface, (196, 228, 210), (cx, cy), 5)
                pygame.draw.circle(surface, garden["bg"], (cx + 3, cy - 3), 2)


def draw_berry_icon(surface, center_x, center_y, radius=7):
    """Small strawberry icon used as the shop currency."""
    pygame.draw.circle(surface, FOOD_COLOR, (center_x, center_y), radius)
    for dx, dy in [(-2, -1), (2, -1), (0, 2)]:
        pygame.draw.circle(surface, (255, 235, 190), (center_x + dx, center_y + dy), 1)
    pygame.draw.line(surface, (110, 175, 125), (center_x, center_y - radius + 1), (center_x - 3, center_y - radius - 3), 2)
    pygame.draw.line(surface, (110, 175, 125), (center_x, center_y - radius + 1), (center_x + 3, center_y - radius - 3), 2)


def draw_shop_button(surface, rect, is_hovered, font, berries):
    """Draws the cosy pill-shaped Shop button for the lobby (matches the music button)."""
    bg = BUTTON_HOVER if is_hovered else BUTTON_IDLE
    border = ACCENT_CORAL if is_hovered else BORDER_COLOR
    draw_rounded_rect(surface, bg, rect, radius=18, border_color=border, border_width=2)

    # Tiny shopping bag icon
    ix, iy = rect.x + 14, rect.centery - 6
    pygame.draw.rect(surface, TITLE_COLOR, (ix, iy, 14, 12), border_radius=3)
    pygame.draw.arc(surface, TITLE_COLOR, (ix + 3, iy - 6, 8, 10), 0, math.pi, 2)

    text_surf = font.render("Shop", True, TEXT_CREAM)
    surface.blit(text_surf, text_surf.get_rect(midleft=(rect.x + 36, rect.centery)))

    count_surf = font.render(str(berries), True, TEXT_CREAM)
    count_rect = count_surf.get_rect(midright=(rect.right - 12, rect.centery))
    surface.blit(count_surf, count_rect)
    draw_berry_icon(surface, count_rect.x - 11, rect.centery + 1, radius=6)


# --- SHOP SCREEN ---

def _draw_preview(surface, rect, category, item, equipped):
    """Draws a tiny garden with a snake wearing the item inside a shop card."""
    cell = 20
    preview = pygame.Surface((rect.width, rect.height))
    skin = item if category == "skin" else equipped["skin"]
    hat = item if category == "hat" else equipped["hat"]
    garden = item if category == "garden" else equipped["garden"]
    draw_garden_background(preview, rect.width, rect.height, cell, garden)

    row = rect.height // cell // 2 + 1
    cols = rect.width // cell
    head_x = cols - 1
    for i in range(4, -1, -1):
        draw_skinned_segment(preview, head_x - i, row, cell, i, (1, 0), skin)
    draw_hat(preview, head_x, row, cell, hat)

    mask = pygame.Surface((rect.width, rect.height), pygame.SRCALPHA)
    pygame.draw.rect(mask, (255, 255, 255, 255), mask.get_rect(), border_radius=10)
    preview = preview.convert_alpha()
    preview.blit(mask, (0, 0), special_flags=pygame.BLEND_RGBA_MIN)
    surface.blit(preview, rect.topleft)


def run_shop(screen, clock, fireflies=None):
    """Displays the snake shop. Returns to the lobby on ESC or the Back button."""
    width, height = screen.get_size()

    font_title = pygame.font.SysFont("georgia, palatino, serif", 44, bold=True)
    font_subtitle = pygame.font.SysFont("verdana, sans-serif", 15)
    font_tab = pygame.font.SysFont("verdana, sans-serif", 15, bold=True)
    font_name = pygame.font.SysFont("verdana, sans-serif", 13, bold=True)
    font_small = pygame.font.SysFont("verdana, sans-serif", 12)
    font_pill = pygame.font.SysFont("verdana, sans-serif", 13, bold=True)
    font_hint = pygame.font.SysFont("verdana, sans-serif", 13)

    data = load_shop_data()
    tab_idx = 0
    selected_idx = 0
    message = "Earn strawberries in any round, then treat your snake!"
    message_col = TEXT_MUTED

    back_rect = pygame.Rect(62, 48, 110, 36)
    wallet_rect = pygame.Rect(628, 48, 112, 36)

    tab_w, tab_h, tab_gap = 132, 34, 12
    tabs_x = width // 2 - (len(CATEGORIES) * tab_w + (len(CATEGORIES) - 1) * tab_gap) // 2
    tab_rects = [pygame.Rect(tabs_x + i * (tab_w + tab_gap), 148, tab_w, tab_h) for i in range(len(CATEGORIES))]

    # 5 x 2 grid of item cards inside the main card
    card_w, card_h, card_gap = 124, 146, 12
    grid_x = width // 2 - (5 * card_w + 4 * card_gap) // 2

    def item_rects(count):
        return [
            pygame.Rect(grid_x + (i % 5) * (card_w + card_gap), 198 + (i // 5) * (card_h + 10), card_w, card_h)
            for i in range(count)
        ]

    def equipped_items():
        return {key: _find_item(key, data["equipped"][key]) for key, _, _ in CATEGORIES}

    def activate(index):
        """Buys or equips the item at `index` in the current tab."""
        nonlocal message, message_col
        key, _, items = CATEGORIES[tab_idx]
        item = items[index]
        if item["id"] in data["owned"][key]:
            data["equipped"][key] = item["id"]
            message, message_col = f"{item['name']} equipped!", SNAKE_HEAD
        elif data["berries"] >= item["price"]:
            data["berries"] -= item["price"]
            data["owned"][key].append(item["id"])
            data["equipped"][key] = item["id"]
            message, message_col = f"You bought {item['name']}!", SNAKE_HEAD
        else:
            need = item["price"] - data["berries"]
            message, message_col = f"You need {need} more strawberries for {item['name']}.", TITLE_COLOR
        save_shop_data(data)

    while True:
        mouse_pos = pygame.mouse.get_pos()
        key, _, items = CATEGORIES[tab_idx]
        rects = item_rects(len(items))

        # --- EVENT HANDLING ---
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                sys.exit()

            if event.type == pygame.KEYDOWN:
                if event.key in (pygame.K_ESCAPE, pygame.K_BACKSPACE):
                    return
                elif event.key in (pygame.K_TAB, pygame.K_q, pygame.K_e):
                    step = -1 if event.key == pygame.K_q else 1
                    tab_idx = (tab_idx + step) % len(CATEGORIES)
                    selected_idx = 0
                elif event.key in (pygame.K_LEFT, pygame.K_a):
                    selected_idx = (selected_idx - 1) % len(items)
                elif event.key in (pygame.K_RIGHT, pygame.K_d):
                    selected_idx = (selected_idx + 1) % len(items)
                elif event.key in (pygame.K_UP, pygame.K_w):
                    selected_idx = max(0, selected_idx - 5)
                elif event.key in (pygame.K_DOWN, pygame.K_s):
                    selected_idx = min(len(items) - 1, selected_idx + 5)
                elif event.key in (pygame.K_RETURN, pygame.K_SPACE):
                    activate(selected_idx)

            if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
                if back_rect.collidepoint(event.pos):
                    return
                for i, rect in enumerate(tab_rects):
                    if rect.collidepoint(event.pos):
                        tab_idx = i
                        selected_idx = 0
                        rects = []  # Do not let the same click buy an item in the new tab
                for i, rect in enumerate(rects):
                    if rect.collidepoint(event.pos):
                        selected_idx = i
                        activate(i)

        key, _, items = CATEGORIES[tab_idx]
        rects = item_rects(len(items))
        selected_idx = min(selected_idx, len(items) - 1)
        equipped = equipped_items()

        # --- RENDERING ---
        screen.fill(BG_COLOR)
        if fireflies:
            for f in fireflies:
                f.update()
                f.draw(screen)

        card_rect = pygame.Rect(36, 32, width - 72, height - 64)
        draw_rounded_rect(screen, CARD_COLOR, card_rect, radius=24, border_color=BORDER_COLOR, border_width=2)

        # Back button (top-left) and strawberry wallet (top-right)
        back_hover = back_rect.collidepoint(mouse_pos)
        draw_rounded_rect(
            screen,
            BUTTON_HOVER if back_hover else BUTTON_IDLE,
            back_rect,
            radius=18,
            border_color=ACCENT_CORAL if back_hover else BORDER_COLOR,
            border_width=2,
        )
        ax, ay = back_rect.x + 18, back_rect.centery
        pygame.draw.lines(screen, TEXT_CREAM, False, [(ax + 5, ay - 6), (ax - 1, ay), (ax + 5, ay + 6)], 2)
        back_surf = font_pill.render("Back", True, TEXT_CREAM)
        screen.blit(back_surf, back_surf.get_rect(midleft=(back_rect.x + 34, back_rect.centery)))

        draw_rounded_rect(screen, PANEL_COLOR, wallet_rect, radius=18, border_color=BORDER_COLOR, border_width=2)
        draw_berry_icon(screen, wallet_rect.x + 22, wallet_rect.centery + 1)
        wallet_surf = font_pill.render(str(data["berries"]), True, TEXT_CREAM)
        screen.blit(wallet_surf, wallet_surf.get_rect(midleft=(wallet_rect.x + 38, wallet_rect.centery)))

        # Title and subtitle
        title_shadow = font_title.render("Snake Shop", True, ACCENT_HONEY)
        screen.blit(title_shadow, title_shadow.get_rect(center=(width // 2 + 2, 86)))
        title_surf = font_title.render("Snake Shop", True, TITLE_COLOR)
        screen.blit(title_surf, title_surf.get_rect(center=(width // 2, 84)))
        sub_surf = font_subtitle.render("Spend your strawberries on cosy cosmetics", True, TEXT_MUTED)
        screen.blit(sub_surf, sub_surf.get_rect(center=(width // 2, 124)))

        # Category tabs
        for i, (_, label, _) in enumerate(CATEGORIES):
            rect = tab_rects[i]
            active = i == tab_idx
            hovered = rect.collidepoint(mouse_pos)
            if active:
                bg, border = ACCENT_SAGE, SNAKE_HEAD
            elif hovered:
                bg, border = BUTTON_HOVER, ACCENT_CORAL
            else:
                bg, border = BUTTON_IDLE, BORDER_COLOR
            draw_rounded_rect(screen, bg, rect, radius=17, border_color=border, border_width=2)
            tab_surf = font_tab.render(label, True, TEXT_CREAM)
            screen.blit(tab_surf, tab_surf.get_rect(center=rect.center))

        # Item cards
        for i, item in enumerate(items):
            rect = rects[i]
            owned = item["id"] in data["owned"][key]
            is_equipped = data["equipped"][key] == item["id"]
            hovered = rect.collidepoint(mouse_pos)
            selected = i == selected_idx

            if is_equipped:
                border, border_w = SNAKE_HEAD, 3
            elif selected or hovered:
                border, border_w = ACCENT_CORAL, 2
            else:
                border, border_w = BORDER_COLOR, 2
            draw_rounded_rect(screen, PANEL_COLOR, rect, radius=16, border_color=border, border_width=border_w)

            _draw_preview(screen, pygame.Rect(rect.x + 8, rect.y + 8, rect.width - 16, 64), key, item, equipped)

            name_surf = font_name.render(item["name"], True, TEXT_CREAM)
            screen.blit(name_surf, name_surf.get_rect(center=(rect.centerx, rect.y + 90)))

            # Status pill: Equipped / Equip / price
            pill = pygame.Rect(rect.x + 14, rect.bottom - 38, rect.width - 28, 26)
            if is_equipped:
                draw_rounded_rect(screen, ACCENT_SAGE, pill, radius=13, border_color=SNAKE_HEAD, border_width=1)
                label_surf = font_small.render("Equipped", True, SELECTED_DESC)
                screen.blit(label_surf, label_surf.get_rect(center=pill.center))
            elif owned:
                pill_bg = MUSIC_ON_HOVER if hovered else CARD_COLOR
                draw_rounded_rect(screen, pill_bg, pill, radius=13, border_color=BORDER_COLOR, border_width=1)
                label_surf = font_small.render("Equip", True, TEXT_CREAM)
                screen.blit(label_surf, label_surf.get_rect(center=pill.center))
            else:
                affordable = data["berries"] >= item["price"]
                pill_bg = BUTTON_HOVER if (hovered and affordable) else BUTTON_IDLE
                draw_rounded_rect(screen, pill_bg, pill, radius=13, border_color=BORDER_COLOR, border_width=1)
                price_surf = font_name.render(str(item["price"]), True, TEXT_CREAM if affordable else TEXT_MUTED)
                total_w = 16 + price_surf.get_width()
                start_x = pill.centerx - total_w // 2
                draw_berry_icon(screen, start_x + 6, pill.centery + 1, radius=5)
                screen.blit(price_surf, price_surf.get_rect(midleft=(start_x + 16, pill.centery)))

        # Message line + controls hint
        msg_surf = font_hint.render(message, True, message_col)
        screen.blit(msg_surf, msg_surf.get_rect(center=(width // 2, 520)))
        hint_surf = font_hint.render("Click or Enter to buy / equip  •  Tab for categories  •  ESC to go back", True, TEXT_MUTED)
        screen.blit(hint_surf, hint_surf.get_rect(center=(width // 2, 546)))

        pygame.display.flip()
        clock.tick(FPS)


# --- GAME INTEGRATION (called once from the lobby; game.py stays unchanged) ---

def connect_to_game():
    """
    Connects the shop to game.py and returns the shop-aware run_game for the lobby.
    The game then draws the equipped garden, skin and hat, and adds every
    strawberry eaten to the shop wallet.
    """
    import game

    if getattr(game, "_shop_connected", False):
        return game.run_game

    original_run_game = game.run_game
    original_save = game.save_high_score
    original_ghost = game.Ghost
    current = {"skin": SKINS[0], "hat": HATS[0], "garden": GARDENS[0], "index": 0, "head": None}

    def run_game(screen, clock, difficulty):
        current["skin"], current["hat"], current["garden"] = get_equipped_items()
        return original_run_game(screen, clock, difficulty)

    def board_background(surface, width, height, cell_size):
        draw_garden_background(surface, width, height, cell_size, current["garden"])

    def snake_segment(surface, x, y, cell_size, is_head=False, direction=(1, 0)):
        if is_head:
            current["index"] = 0
            current["head"] = (x, y)
        else:
            current["index"] += 1
        draw_skinned_segment(surface, x, y, cell_size, current["index"], direction, current["skin"])

    def save_high_score(score, mode):
        add_berries(score)  # Every strawberry eaten goes into the shop wallet
        return original_save(score, mode)

    class HatGhost(original_ghost):
        """Same ghost; it is drawn right after the snake, so the hat goes on the head here."""

        def draw(self, screen, tile_size):
            if current["head"] is not None:
                draw_hat(screen, current["head"][0], current["head"][1], tile_size, current["hat"])
            super().draw(screen, tile_size)

    game.run_game = run_game
    game.draw_board_background = board_background
    game.draw_snake_segment = snake_segment
    game.save_high_score = save_high_score
    game.Ghost = HatGhost
    game._shop_connected = True
    return run_game
