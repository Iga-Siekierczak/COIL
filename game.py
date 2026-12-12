import pygame
import sys
import random
import os
import json
from ghost import Ghost
from design import (
    BG_COLOR,
    CARD_COLOR,
    GRID_COLOR,
    SNAKE_HEAD,
    SNAKE_BODY,
    FOOD_COLOR,
    TEXT_CREAM,
    TEXT_MUTED,
    ACCENT_HONEY,
    ACCENT_CORAL,
    TITLE_COLOR,
    BORDER_COLOR,
    OVERLAY_COLOR,
    OBSTACLE_COLOR,
    OBSTACLE_HIGHLIGHT,
    OBSTACLE_BORDER,
    OBSTACLE_MOSS,
    draw_board_background,
    draw_obstacle,
    draw_food,
    draw_snake_segment,
    draw_rounded_rect,
)

# --- BOARD CONFIGURATION ---
CELL_SIZE = 25
SCORES_FILE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "high_scores.json")
MAX_HIGH_SCORES = 5


def load_high_scores():
    """Loads the top 5 high scores from disk, sorted from highest to lowest."""
    if not os.path.exists(SCORES_FILE):
        return []
    try:
        with open(SCORES_FILE, "r", encoding="utf-8") as f:
            data = json.load(f)
        if not isinstance(data, list):
            return []
        valid = []
        for entry in data:
            if (
                isinstance(entry, dict)
                and isinstance(entry.get("score"), int)
                and entry["score"] > 0
                and isinstance(entry.get("mode"), str)
            ):
                valid.append({"score": entry["score"], "mode": entry["mode"]})
        valid.sort(key=lambda item: item["score"], reverse=True)
        return valid[:MAX_HIGH_SCORES]
    except (OSError, json.JSONDecodeError, TypeError, ValueError):
        return []


def save_high_score(score, mode):
    """Records a completed round's score if > 0 and keeps the top 5. Returns True if it made Top 5."""
    if score <= 0:
        return False
    scores = load_high_scores()
    new_entry = {"score": int(score), "mode": str(mode)}
    scores.append(new_entry)
    scores.sort(key=lambda item: item["score"], reverse=True)
    top_scores = scores[:MAX_HIGH_SCORES]
    made_top = new_entry in top_scores
    try:
        with open(SCORES_FILE, "w", encoding="utf-8") as f:
            json.dump(top_scores, f, indent=2)
    except OSError:
        pass
    return made_top


def generate_obstacles(difficulty, snake, cols, rows):
    """Generates fair, well-spaced garden stone obstacles for Medium and Hard levels."""
    mode = difficulty.get("name", "Easy").lower()
    if mode == "medium":
        shapes = ["line3", "line3", "line2", "line2", "line2"]
        spacing = 2
    elif mode == "hard":
        shapes = ["box2", "box2", "line4", "line4", "line3", "line3", "line3", "line2", "line2"]
        spacing = 1
    else:
        return set()

    # Keep a generous safe corridor around the initial snake so the player never crashes on spawn
    head_x, head_y = snake[0]
    safe_zone = {
        (x, y)
        for x in range(head_x - 4, head_x + 7)
        for y in range(head_y - 2, head_y + 3)
    }

    obstacles = set()
    margin = 2  # Keep a 2-cell border highway and clear top HUD area

    for shape in shapes:
        for _ in range(120):
            x = random.randint(margin, cols - margin - 1)
            y = random.randint(margin, rows - margin - 1)

            if shape == "box2":
                cells = [(x, y), (x + 1, y), (x, y + 1), (x + 1, y + 1)]
            else:
                length = int(shape[-1])
                horizontal = random.choice((True, False))
                if horizontal:
                    cells = [(x + i, y) for i in range(length)]
                else:
                    cells = [(x, y + i) for i in range(length)]

            # Ensure all cells stay inside the safe interior margin
            if any(
                not (margin <= cx <= cols - margin - 1 and margin <= cy <= rows - margin - 1)
                for cx, cy in cells
            ):
                continue

            # Avoid initial snake spawn area
            if any(cell in safe_zone for cell in cells):
                continue

            # Keep a buffer around existing clusters so no dead-ends or enclosed pockets form
            too_close = False
            for cx, cy in cells:
                for dx in range(-spacing, spacing + 1):
                    for dy in range(-spacing, spacing + 1):
                        if (cx + dx, cy + dy) in obstacles:
                            too_close = True
                            break
                    if too_close:
                        break
                if too_close:
                    break

            if not too_close:
                obstacles.update(cells)
                break

    return obstacles


def spawn_food(snake, obstacles, cols, rows, ghost=None):
    """Finds a random empty grid cell for the food, avoiding snake and obstacles."""
    occupied = set(snake) | obstacles
    if ghost is not None and ghost.enabled:
        occupied.add(ghost.position)
    free_cells = [
        (x, y)
        for x in range(cols)
        for y in range(rows)
        if (x, y) not in occupied
    ]
    if not free_cells:
        return None
    return random.choice(free_cells)


def run_game(screen, clock, difficulty):
    """Runs the core Snake gameplay loop using the selected difficulty."""
    width, height = screen.get_size()
    cols = width // CELL_SIZE
    rows = height // CELL_SIZE
    speed = difficulty["speed"]
    ghost_enabled = difficulty.get("ghost", True)

    font_hud = pygame.font.SysFont("verdana, sans-serif", 18, bold=True)
    font_over = pygame.font.SysFont("georgia, palatino, serif", 48, bold=True)
    font_info = pygame.font.SysFont("verdana, sans-serif", 18)

    # Initial snake state (3 segments in the center of the board)
    start_x, start_y = cols // 2, rows // 2
    snake = [
        (start_x, start_y),
        (start_x - 1, start_y),
        (start_x - 2, start_y),
    ]
    direction = (1, 0)       # Moving right initially
    next_direction = (1, 0)  # Buffer to prevent self-collision on rapid key presses

    obstacles = generate_obstacles(difficulty, snake, cols, rows)
    ghost = Ghost(cols, rows, snake, enabled=ghost_enabled, move_delay=3)
    food = spawn_food(snake, obstacles, cols, rows, ghost)
    score = 0
    started = False
    game_over = False
    score_recorded = False
    is_new_top_score = False
    ignored_start_keys = {
        pygame.K_LSHIFT, pygame.K_RSHIFT,
        pygame.K_LCTRL, pygame.K_RCTRL,
        pygame.K_LALT, pygame.K_RALT,
        pygame.K_LMETA, pygame.K_RMETA,
        pygame.K_CAPSLOCK,
    }

    while True:
        # --- EVENT HANDLING ---
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                sys.exit()

            if event.type == pygame.KEYDOWN:
                if not game_over:
                    if event.key == pygame.K_ESCAPE:
                        return  # Return to lobby
                    if event.key in (pygame.K_UP, pygame.K_w) and direction != (0, 1):
                        next_direction = (0, -1)
                    elif event.key in (pygame.K_DOWN, pygame.K_s) and direction != (0, -1):
                        next_direction = (0, 1)
                    elif event.key in (pygame.K_LEFT, pygame.K_a) and direction != (1, 0):
                        next_direction = (-1, 0)
                    elif event.key in (pygame.K_RIGHT, pygame.K_d) and direction != (-1, 0):
                        next_direction = (1, 0)
                    if not started and event.key not in ignored_start_keys:
                        started = True
                else:
                    if event.key in (pygame.K_r, pygame.K_SPACE, pygame.K_RETURN):
                        return run_game(screen, clock, difficulty)  # Restart round
                    elif event.key == pygame.K_ESCAPE:
                        return  # Return to lobby

        # --- GAME LOGIC ---
        if started and not game_over:
            direction = next_direction
            head_x, head_y = snake[0]
            new_head = ((head_x + direction[0]) % cols, (head_y + direction[1]) % rows)  # Wrap around the edges like Nokia Snake

            # Check wall, self, or obstacle collision
            hit_wall = not (0 <= new_head[0] < cols and 0 <= new_head[1] < rows)
            hit_self = new_head in snake
            hit_obstacle = new_head in obstacles

            if hit_wall or hit_self or hit_obstacle:
                game_over = True
            else:
                snake.insert(0, new_head)

                if ghost.check_collision(snake):
                    game_over = True
                else:
                    if new_head == food:
                        score += 1
                        food = spawn_food(snake, obstacles, cols, rows, ghost)
                        if food is None:
                            game_over = True
                    else:
                        snake.pop()  # Remove tail segment if no food was eaten

                    if not game_over:
                        ghost.update()
                        if ghost.check_collision(snake):
                            game_over = True

            if game_over and not score_recorded:
                is_new_top_score = save_high_score(score, difficulty["name"])
                score_recorded = True

        # --- RENDERING ---
        draw_board_background(screen, width, height, CELL_SIZE)

        # Draw obstacles (garden stones)
        for obs_x, obs_y in obstacles:
            draw_obstacle(screen, obs_x, obs_y, CELL_SIZE)

        # Draw food (strawberry)
        if food is not None:
            draw_food(screen, food[0], food[1], CELL_SIZE)

        # Draw snake segments
        for i, (seg_x, seg_y) in enumerate(snake):
            draw_snake_segment(
                screen,
                seg_x,
                seg_y,
                CELL_SIZE,
                is_head=(i == 0),
                direction=direction,
            )

        # Draw moving Pac-Man ghost obstacle
        ghost.draw(screen, CELL_SIZE)
        
        # Draw HUD (Score & Difficulty)
        hud_text = f"Score: {score}   |   Mode: {difficulty['name']}"
        hud_surf = font_hud.render(hud_text, True, TEXT_CREAM)
        screen.blit(hud_surf, (16, 12))

        # Draw "waiting to start" prompt banner at the bottom
        if not started and not game_over:
            ready_surf = font_info.render("Press any key to start  •  ESC for Lobby", True, TITLE_COLOR)
            banner_rect = pygame.Rect(0, 0, ready_surf.get_width() + 44, 44)
            banner_rect.center = (width // 2, height - 46)
            draw_rounded_rect(screen, CARD_COLOR, banner_rect, radius=22, border_color=BORDER_COLOR, border_width=2)
            screen.blit(ready_surf, ready_surf.get_rect(center=banner_rect.center))

        # Draw Game Over overlay
        if game_over:
            overlay = pygame.Surface((width, height), pygame.SRCALPHA)
            overlay.fill(OVERLAY_COLOR)
            screen.blit(overlay, (0, 0))

            card_h = 228 if is_new_top_score else 204
            card_rect = pygame.Rect(0, 0, 460, card_h)
            card_rect.center = (width // 2, height // 2 + 6)
            draw_rounded_rect(screen, CARD_COLOR, card_rect, radius=24, border_color=BORDER_COLOR, border_width=2)

            over_surf = font_over.render("Game Over", True, TITLE_COLOR)
            screen.blit(over_surf, over_surf.get_rect(center=(width // 2, height // 2 - 45)))

            final_score = font_info.render(f"Final Score: {score}", True, TEXT_CREAM)
            screen.blit(final_score, final_score.get_rect(center=(width // 2, height // 2 + 10)))

            if is_new_top_score:
                top_surf = font_hud.render("New Top 5 Score!", True, SNAKE_HEAD)
                screen.blit(top_surf, top_surf.get_rect(center=(width // 2, height // 2 + 38)))
                prompt_y = height // 2 + 72
            else:
                prompt_y = height // 2 + 50

            prompt_surf = font_info.render("Press R to Play Again  •  ESC for Lobby", True, TEXT_MUTED)
            screen.blit(prompt_surf, prompt_surf.get_rect(center=(width // 2, prompt_y)))

        pygame.display.flip()
        clock.tick(60 if not started else speed)
