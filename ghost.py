import math
import random
from typing import List, Tuple
import pygame


class Ghost:
    def __init__(
        self,
        grid_width: int,
        grid_height: int,
        snake_body: List[Tuple[int, int]],
        enabled: bool = True,
        move_delay: int = 3,
    ):
        """
        Initializes the ghost (obstacle) on the game board.
        :param grid_width: Board width in grid tiles
        :param grid_height: Board height in grid tiles
        :param snake_body: List of (x, y) coordinates of snake segments
        :param enabled: Whether the ghost is enabled (lobby option)
        :param move_delay: Number of snake moves per ghost step (higher value = slower)
        """
        self.grid_width = grid_width
        self.grid_height = grid_height
        self.enabled = enabled
        self.move_delay = move_delay

        self.x: int = 0
        self.y: int = 0
        self.dx: int = 1
        self.dy: int = 0
        self.tick_counter: int = 0

        self.reset(snake_body)

    @property
    def position(self) -> Tuple[int, int]:
        """Returns the current (x, y) grid position of the ghost."""
        return (self.x, self.y)

    def toggle(self) -> bool:
        """Toggles the enabled/disabled state of the ghost (useful in the lobby)."""
        self.enabled = not self.enabled
        return self.enabled

    def reset(self, snake_body: List[Tuple[int, int]]) -> None:
        """Places the ghost at a safe distance from the snake at the start of a round."""
        self.tick_counter = 0
        if not self.enabled:
            return

        self.x, self.y = self._find_safe_spawn(snake_body)
        self.dx, self.dy = random.choice([(1, 0), (-1, 0), (0, 1), (0, -1)])

    def _find_safe_spawn(self, snake_body: List[Tuple[int, int]]) -> Tuple[int, int]:
        """Finds a random spawn tile away from the snake's head."""
        head_x, head_y = snake_body[0]

        # Try to find a tile at least 6 tiles away from the head
        for _ in range(150):
            x = random.randint(0, self.grid_width - 1)
            y = random.randint(0, self.grid_height - 1)
            if math.hypot(x - head_x, y - head_y) >= 6 and (x, y) not in snake_body:
                return (x, y)

        # Fallback for small boards: any free tile outside the snake's body
        for _ in range(150):
            x = random.randint(0, self.grid_width - 1)
            y = random.randint(0, self.grid_height - 1)
            if (x, y) not in snake_body:
                return (x, y)

        return (0, 0)

    def update(self) -> None:
        """Moves the ghost across the map according to the configured delay."""
        if not self.enabled:
            return

        self.tick_counter += 1
        if self.tick_counter % self.move_delay != 0:
            return

        next_x = self.x + self.dx
        next_y = self.y + self.dy
        hits_wall = not (0 <= next_x < self.grid_width and 0 <= next_y < self.grid_height)

        # Change direction at board edges or randomly (25% chance) to roam the map
        if hits_wall or random.random() < 0.25:
            all_dirs = [(1, 0), (-1, 0), (0, 1), (0, -1)]
            valid_dirs = [
                (dx, dy)
                for dx, dy in all_dirs
                if 0 <= self.x + dx < self.grid_width
                and 0 <= self.y + dy < self.grid_height
                and (hits_wall or (dx, dy) != (-self.dx, -self.dy))
            ]
            if valid_dirs:
                self.dx, self.dy = random.choice(valid_dirs)

        self.x += self.dx
        self.y += self.dy

    def check_collision(self, snake_body: List[Tuple[int, int]]) -> bool:
        """Returns True if the snake ran into the ghost or the ghost moved onto the snake."""
        if not self.enabled:
            return False
        return self.position in snake_body

    def draw(self, screen: pygame.Surface, tile_size: int) -> None:
        """Draws a red Pac-Man style ghost directly onto the screen."""
        if not self.enabled:
            return

        pad = max(2, int(tile_size * 0.08))
        px = self.x * tile_size + pad
        py = self.y * tile_size + pad
        w = tile_size - pad * 2
        h = tile_size - pad * 2
        r = max(2, w // 2)
        body_w = r * 2
        wave_h = max(2, int(h * 0.18))
        color = (140, 155, 240)

        # Rounded head and torso
        pygame.draw.circle(screen, color, (px + r, py + r), r)
        pygame.draw.rect(screen, color, (px, py + r, body_w, max(1, h - r - wave_h)))

        # Wavy bottom (3 spikes)
        base_y = py + h - wave_h
        tip_y = py + h
        seg = body_w / 3
        for i in range(3):
            x1 = px + i * seg
            x2 = px + (i + 1) * seg
            xm = (x1 + x2) / 2
            pygame.draw.polygon(screen, color, [(x1, base_y), (x2, base_y), (xm, tip_y)])

        # Eyes looking in the direction of movement
        eye_r = max(2, int(w * 0.17))
        pupil_r = max(1, int(eye_r * 0.55))
        look_x = int(self.dx * w * 0.08)
        look_y = int(self.dy * h * 0.08)

        for ratio_x in (0.33, 0.67):
            ex = px + int(body_w * ratio_x) + look_x
            ey = py + int(h * 0.42) + look_y
            pygame.draw.circle(screen, (255, 255, 255), (ex, ey), eye_r)
            pygame.draw.circle(
                screen,
                (20, 90, 220),
                (ex + int(self.dx * eye_r * 0.35), ey + int(self.dy * eye_r * 0.35)),
                pupil_r,
            )