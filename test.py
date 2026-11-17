
import pygame
import random
import math

pygame.init()

# Screen
WIDTH = 1000
HEIGHT = 700
screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("Snack Restaurant - Cooking Challenge")

clock = pygame.time.Clock()

# Colors
CREAM = (255, 245, 225)
BROWN = (105, 62, 42)
ORANGE = (255, 160, 65)
PINK = (255, 190, 190)
GREEN = (100, 185, 115)
WHITE = (255, 255, 255)
DARK = (55, 45, 50)
YELLOW = (255, 215, 80)

font = pygame.font.SysFont("arial", 25, bold=True)
small_font = pygame.font.SysFont("arial", 18)
big_font = pygame.font.SysFont("arial", 42, bold=True)

# Food menu
foods = {
    "Burger": (ORANGE, "A burger"),
    "Pizza": ((240, 100, 75), "A pizza"),
    "Fries": (YELLOW, "French fries"),
    "Donut": (PINK, "A donut"),
    "Cookie": ((170, 110, 70), "A cookie"),
    "Ice Cream": ((160, 210, 245), "Ice cream")
}

# Game variables
score = 0
selected_food = None
message = "Welcome! Let's start cooking!"
message_color = DARK
game_time = 90
start_ticks = pygame.time.get_ticks()
game_over = False

# Buttons
food_buttons = {}

for i, food in enumerate(foods):
    x = 55 + i * 150
    food_buttons[food] = pygame.Rect(x, 425, 130, 135)

serve_button = pygame.Rect(390, 590, 220, 65)


def draw_text(text, font, color, x, y):
    image = font.render(text, True, color)
    screen.blit(image, (x, y))


def draw_food(name, x, y):
    """Draw simple cartoon food illustrations."""

    if name == "Burger":
        pygame.draw.rect(screen, (90, 50, 30),
                         (x-32, y+5, 64, 18), border_radius=8)
        pygame.draw.ellipse(screen, (245, 175, 75),
                            (x-35, y-18, 70, 35))
        pygame.draw.rect(screen, GREEN,
                         (x-31, y+2, 62, 8))
        pygame.draw.rect(screen, (210, 60, 45),
                         (x-30, y+10, 60, 7))

    elif name == "Pizza":
        points = [(x, y-35), (x-40, y+30), (x+40, y+30)]
        pygame.draw.polygon(screen, (245, 190, 100), points)
        pygame.draw.lines(screen, (170, 90, 40), True, points, 5)
        for dx, dy in [(-12, 0), (12, 5), (0, 18)]:
            pygame.draw.circle(screen, (200, 50, 45),
                               (x+dx, y+dy), 6)

    elif name == "Fries":
        pygame.draw.rect(screen, (210, 65, 55),
                         (x-29, y-5, 58, 43), border_radius=7)
        for dx in [-20, -7, 7, 20]:
            pygame.draw.rect(screen, YELLOW,
                             (x+dx-5, y-32, 10, 45),
                             border_radius=3)

    elif name == "Donut":
        pygame.draw.circle(screen, (175, 100, 55), (x, y), 34)
        pygame.draw.circle(screen, PINK, (x, y), 27)
        pygame.draw.circle(screen, CREAM, (x, y), 11)
        for dx, dy in [(-15, -15), (15, -8), (5, 18)]:
            pygame.draw.circle(screen, YELLOW,
                               (x+dx, y+dy), 3)

    elif name == "Cookie":
        pygame.draw.circle(screen, (190, 125, 65), (x, y), 32)
        for dx, dy in [(-13, -10), (12, -15),
                       (0, 5), (-12, 15), (16, 12)]:
            pygame.draw.circle(screen, (80, 45, 30),
                               (x+dx, y+dy), 5)

    elif name == "Ice Cream":
        points = [(x-25, y+5), (x+25, y+5), (x, y+43)]
        pygame.draw.polygon(screen, (200, 140, 75), points)
        pygame.draw.circle(screen, (250, 150, 190),
                           (x, y-12), 25)
        pygame.draw.circle(screen, (255, 220, 100),
                           (x-15, y-25), 13)


def new_order():
    food = random.choice(list(foods.keys()))
    return food


current_order = new_order()


def draw_customer():
    # Customer background
    pygame.draw.rect(screen, (255, 220, 195),
                     (280, 150, 440, 235), border_radius=25)

    # Customer head
    pygame.draw.circle(screen, (245, 190, 145),
                       (500, 225), 48)

    # Hair
    pygame.draw.arc(screen, BROWN,
                    (452, 180, 96, 70), 0, math.pi, 7)

    # Eyes
    pygame.draw.circle(screen, DARK, (482, 220), 4)
    pygame.draw.circle(screen, DARK, (518, 220), 4)

    # Smile
    pygame.draw.arc(screen, DARK,
                    (485, 230, 30, 20), 0, math.pi, 3)

    # Body
    pygame.draw.rect(screen, GREEN,
                     (455, 275, 90, 65), border_radius=20)

    # Speech bubble
    pygame.draw.rect(screen, WHITE,
                     (300, 105, 400, 65), border_radius=15)
    draw_text("Hello! I would like a " + foods[current_order][1] + "!",
              small_font, DARK, 315, 125)


def draw_game():
    screen.fill(CREAM)

    # Restaurant wall
    pygame.draw.rect(screen, (255, 225, 185),
                     (0, 0, WIDTH, 90))

    draw_text("SNACK RESTAURANT", big_font, BROWN, 275, 20)

    # Score and time
    pygame.draw.rect(screen, WHITE,
                     (30, 105, 210, 65), border_radius=15)
    draw_text("Score: " + str(score),
              font, DARK, 55, 120)

    remaining = max(0, game_time -
                    (pygame.time.get_ticks() - start_ticks) // 1000)

    pygame.draw.rect(screen, WHITE,
                     (760, 105, 210, 65), border_radius=15)
    draw_text("Time: " + str(remaining) + "s",
              font, DARK, 790, 120)

    draw_customer()

    # Kitchen counter
    pygame.draw.rect(screen, (220, 155, 100),
                     (25, 390, 950, 185),
                     border_radius=25)

    draw_text("CHOOSE YOUR FOOD!", font, WHITE, 365, 395)

    # Food cards
    for name, rect in food_buttons.items():
        color = foods[name][0]

        pygame.draw.rect(screen, WHITE, rect,
                         border_radius=15)

        if selected_food == name:
            pygame.draw.rect(screen, GREEN, rect,
                             width=5, border_radius=15)

        draw_food(name, rect.centerx, rect.y + 55)

        label = small_font.render(name, True, DARK)
        screen.blit(label,
                    (rect.centerx - label.get_width() // 2,
                     rect.y + 100))

    # Message
    pygame.draw.rect(screen, WHITE,
                     (110, 575, 780, 40),
                     border_radius=10)
    draw_text(message, small_font,
              message_color, 125, 585)

    # Serve button
    pygame.draw.rect(screen, GREEN, serve_button,
                     border_radius=15)
    draw_text("SERVE FOOD!", font, WHITE, 415, 608)


def draw_game_over():
    screen.fill(CREAM)

    draw_text("RESTAURANT CLOSED!",
              big_font, BROWN, 245, 220)

    draw_text("Your final score: " + str(score),
              font, DARK, 375, 310)

    draw_text("Thanks for playing!",
              font, GREEN, 390, 370)

    draw_text("Close the window to exit.",
              small_font, DARK, 390, 430)


# Main game loop
running = True

while running:
    clock.tick(60)

    remaining = max(0, game_time -
                    (pygame.time.get_ticks() - start_ticks) // 1000)

    if remaining <= 0:
        game_over = True

    for event in pygame.event.get():

        if event.type == pygame.QUIT:
            running = False

        if event.type == pygame.MOUSEBUTTONDOWN and not game_over:

            mouse = event.pos

            # Select food
            for name, rect in food_buttons.items():
                if rect.collidepoint(mouse):
                    selected_food = name
                    message = "You selected " + name + "!"
                    message_color = DARK

            # Serve food
            if serve_button.collidepoint(mouse):

                if selected_food is None:
                    message = "Please choose a food first!"
                    message_color = (200, 50, 50)

                elif selected_food == current_order:
                    score += 1
                    message = "Excellent! The customer is happy!"
                    message_color = GREEN
                    current_order = new_order()
                    selected_food = None

                else:
                    message = "Oops! That's not the right food!"
                    message_color = (200, 50, 50)
                    selected_food = None

    if game_over:
        draw_game_over()
    else:
        draw_game()

    pygame.display.flip()

pygame.quit()
