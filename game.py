import pygame
import sys
import random

# --- BOARD & COLORS CONFIGURATION ---
CELL_SIZE = 25
BG_COLOR = (36, 42, 36)          # Deep sage green (background)
GRID_COLOR = (43, 50, 43)        # Subtle grid lines
SNAKE_HEAD = (163, 201, 150)     # Lighter sage green
SNAKE_BODY = (138, 177, 125)     # Classic sage green
FOOD_COLOR = (224, 122, 95)      # Soft coral (berry/apple)
TEXT_CREAM = (245, 238, 220)     # Warm cream text
ACCENT_HONEY = (233, 196, 106)   # Warm honey highlight


def spawn_food(snake, cols, rows):
    """Finds a random empty grid cell for the food."""
    while True:
        pos = (random.randint(0, cols - 1), random.randint(0, rows - 1))
        if pos not in snake:
            return pos


def run_game(screen, clock, difficulty):
    """Runs the core Snake gameplay loop using the selected difficulty."""
    width, height = screen.get_size()
    cols = width // CELL_SIZE
    rows = height // CELL_SIZE
    speed = difficulty["speed"]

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

    food = spawn_food(snake, cols, rows)
    score = 0
    game_over = False

    while True:
        # --- EVENT HANDLING ---
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                sys.exit()

            if event.type == pygame.KEYDOWN:
                if not game_over:
                    if event.key in (pygame.K_UP, pygame.K_w) and direction != (0, 1):
                        next_direction = (0, -1)
                    elif event.key in (pygame.K_DOWN, pygame.K_s) and direction != (0, -1):
                        next_direction = (0, 1)
                    elif event.key in (pygame.K_LEFT, pygame.K_a) and direction != (1, 0):
                        next_direction = (-1, 0)
                    elif event.key in (pygame.K_RIGHT, pygame.K_d) and direction != (-1, 0):
                        next_direction = (1, 0)
                    elif event.key == pygame.K_ESCAPE:
                        return  # Return to lobby
                else:
                    if event.key in (pygame.K_r, pygame.K_SPACE, pygame.K_RETURN):
                        return run_game(screen, clock, difficulty)  # Restart round
                    elif event.key == pygame.K_ESCAPE:
                        return  # Return to lobby

        # --- GAME LOGIC ---
        if not game_over:
            direction = next_direction
            head_x, head_y = snake[0]
            new_head = (head_x + direction[0], head_y + direction[1])

            # Check wall or self collision
            hit_wall = not (0 <= new_head[0] < cols and 0 <= new_head[1] < rows)
            hit_self = new_head in snake

            if hit_wall or hit_self:
                game_over = True
            else:
                snake.insert(0, new_head)

                if new_head == food:
                    score += 1
                    food = spawn_food(snake, cols, rows)
                else:
                    snake.pop()  # Remove tail segment if no food was eaten

        # --- RENDERING ---
        screen.fill(BG_COLOR)

        # Draw subtle background grid
        for x in range(0, width, CELL_SIZE):
            pygame.draw.line(screen, GRID_COLOR, (x, 0), (x, height))
        for y in range(0, height, CELL_SIZE):
            pygame.draw.line(screen, GRID_COLOR, (0, y), (width, y))

        # Draw food (rounded berry)
        food_rect = pygame.Rect(
            food[0] * CELL_SIZE + 3,
            food[1] * CELL_SIZE + 3,
            CELL_SIZE - 6,
            CELL_SIZE - 6
        )
        pygame.draw.rect(screen, FOOD_COLOR, food_rect, border_radius=8)

        # Draw snake segments
        for i, (seg_x, seg_y) in enumerate(snake):
            seg_rect = pygame.Rect(
                seg_x * CELL_SIZE + 1,
                seg_y * CELL_SIZE + 1,
                CELL_SIZE - 2,
                CELL_SIZE - 2
            )
            color = SNAKE_HEAD if i == 0 else SNAKE_BODY
            pygame.draw.rect(screen, color, seg_rect, border_radius=6)

        # Draw HUD (Score & Difficulty)
        hud_text = f"Score: {score}   |   Mode: {difficulty['name']}"
        hud_surf = font_hud.render(hud_text, True, TEXT_CREAM)
        screen.blit(hud_surf, (16, 12))

        # Draw Game Over overlay
        if game_over:
            overlay = pygame.Surface((width, height), pygame.SRCALPHA)
            overlay.fill((20, 25, 20, 185))
            screen.blit(overlay, (0, 0))

            over_surf = font_over.render("Game Over", True, ACCENT_HONEY)
            screen.blit(over_surf, over_surf.get_rect(center=(width // 2, height // 2 - 45)))

            final_score = font_info.render(f"Final Score: {score}", True, TEXT_CREAM)
            screen.blit(final_score, final_score.get_rect(center=(width // 2, height // 2 + 10)))

            prompt_surf = font_info.render("Press R to Play Again  •  ESC for Lobby", True, TEXT_CREAM)
            screen.blit(prompt_surf, prompt_surf.get_rect(center=(width // 2, height // 2 + 50)))

        pygame.display.flip()
        clock.tick(speed)
        