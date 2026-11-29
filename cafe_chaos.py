import pygame
import random
import sys

pygame.init()

# Window
WIDTH, HEIGHT = 850, 600
screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("Cafe Chaos - Catch the Ingredients!")

clock = pygame.time.Clock()

# Fonts
font = pygame.font.Font(None, 30)
big_font = pygame.font.Font(None, 65)
small_font = pygame.font.Font(None, 22)

# Colours
CREAM = (255, 242, 218)
BROWN = (100, 55, 30)
DARK = (55, 35, 25)
PINK = (255, 180, 180)
WHITE = (255, 255, 255)
GREEN = (70, 170, 90)

# Ingredients and their colours
ingredients = {
    "Tomato": (230, 55, 55),
    "Cheese": (255, 210, 60),
    "Bread": (190, 125, 65),
    "Lettuce": (80, 180, 75),
    "Patty": (110, 65, 40),
    "Onion": (190, 130, 200),
    "Dough": (230, 190, 130)
}

# Recipes
recipes = {
    "Burger": ["Bread", "Patty", "Lettuce", "Tomato"],
    "Pizza": ["Dough", "Cheese", "Tomato", "Onion"],
    "Sandwich": ["Bread", "Cheese", "Lettuce", "Tomato"]
}

# Basket
basket = pygame.Rect(350, 510, 150, 55)
basket_speed = 8

# Game variables
score = 0
lives = 10
falling_items = []
collected = []
current_order = ""
game_over = False
spawn_timer = 0
game_started = False


def new_order():
    global current_order, collected
    current_order = random.choice(list(recipes.keys()))
    collected = []


def draw_text(text, font, colour, x, y):
    image = font.render(text, True, colour)
    screen.blit(image, (x, y))


def draw_background():
    screen.fill(CREAM)

    # Cafe wall
    pygame.draw.rect(screen, (245, 218, 185), (0, 0, WIDTH, 450))

    # Floor
    pygame.draw.rect(screen, (170, 115, 75), (0, 450, WIDTH, 150))

    # Window
    pygame.draw.rect(screen, WHITE, (40, 100, 180, 150))
    pygame.draw.rect(screen, (100, 170, 210), (48, 108, 164, 134))
    pygame.draw.line(screen, WHITE, (130, 108), (130, 242), 5)
    pygame.draw.line(screen, WHITE, (48, 175), (212, 175), 5)

    # Cafe sign
    pygame.draw.rect(screen, BROWN, (300, 35, 250, 55), border_radius=12)
    draw_text("CAFE CHAOS", font, WHITE, 350, 53)

    # Counter
    pygame.draw.rect(screen, BROWN, (0, 460, WIDTH, 25))


def draw_basket():
    # Basket handle
    pygame.draw.arc(
        screen, DARK,
        (basket.x + 20, basket.y - 35, 110, 70),
        0, 3.14, 7
    )

    # Basket body
    pygame.draw.rect(screen, BROWN, basket, border_radius=10)

    # Basket lines
    for x in range(basket.x + 20, basket.x + 145, 30):
        pygame.draw.line(
            screen, (220, 160, 100),
            (x, basket.y + 8),
            (x, basket.y + 45), 4
        )


def draw_ingredient(item):
    x, y = int(item["x"]), int(item["y"])
    colour = ingredients[item["name"]]

    pygame.draw.circle(screen, colour, (x, y), 24)
    pygame.draw.circle(screen, WHITE, (x, y), 24, 2)

    label = small_font.render(item["name"][:3], True, DARK)
    screen.blit(label, label.get_rect(center=(x, y)))


def draw_hud():
    pygame.draw.rect(screen, WHITE, (570, 105, 245, 135), border_radius=12)

    draw_text("YOUR ORDER", font, BROWN, 590, 115)
    draw_text(current_order, font, DARK, 590, 148)

    required = recipes[current_order]

    for i, ingredient in enumerate(required):
        colour = GREEN if ingredient in collected else DARK
        mark = "✓" if ingredient in collected else "○"
        draw_text(mark + " " + ingredient, small_font, colour,
                  590 + (i % 2) * 110, 185 + (i // 2) * 23)

    draw_text("SCORE: " + str(score), font, DARK, 30, 25)
    draw_text("LIVES: " + "♥ " * lives, font, (200, 40, 50), 30, 60)


def reset_game():
    global score, lives, falling_items, game_over
    global game_started, basket

    score = 0
    lives = 3
    falling_items = []
    basket.x = 350
    game_over = False
    game_started = True
    new_order()


new_order()

# Main game loop
while True:

    clock.tick(60)

    for event in pygame.event.get():

        if event.type == pygame.QUIT:
            pygame.quit()
            sys.exit()

        if event.type == pygame.KEYDOWN:

            if event.key == pygame.K_ESCAPE:
                pygame.quit()
                sys.exit()

            if event.key == pygame.K_SPACE and not game_started:
                reset_game()

            if event.key == pygame.K_r and game_over:
                reset_game()

    keys = pygame.key.get_pressed()

    if game_started and not game_over:

        # Move basket
        if keys[pygame.K_LEFT] or keys[pygame.K_a]:
            basket.x -= basket_speed

        if keys[pygame.K_RIGHT] or keys[pygame.K_d]:
            basket.x += basket_speed

        basket.x = max(0, min(WIDTH - basket.width, basket.x))

        # Spawn ingredients
        spawn_timer += 1

        if spawn_timer > 75:
            name = random.choice(list(ingredients.keys()))

            falling_items.append({
                "x": random.randint(35, WIDTH - 35),
                "y": -30,
                "name": name,
                "speed": random.randint(2, 3) + score // 200
            })

            spawn_timer = 0

        # Move and catch ingredients
        for item in falling_items[:]:

            item["y"] += item["speed"]

            item_rect = pygame.Rect(
                item["x"] - 22,
                item["y"] - 22,
                44, 44
            )

            if basket.colliderect(item_rect):

                if item["name"] in recipes[current_order] and item["name"] not in collected:
                    collected.append(item["name"])
                    score += 10
                else:
                    lives -= 1

                falling_items.remove(item)

            elif item["y"] > HEIGHT:
                falling_items.remove(item)

            if lives <= 0:
                game_over = True

        # Complete the order
        if len(collected) == len(recipes[current_order]):
            score += 50
            new_order()

    # Draw everything
    draw_background()
    draw_hud()

    for item in falling_items:
        draw_ingredient(item)

    draw_basket()

    # Game over screen
    if game_over:
        pygame.draw.rect(screen, DARK, (170, 190, 510, 220), border_radius=20)

        draw_text("GAME OVER!", big_font, PINK, 275, 225)
        draw_text("Final Score: " + str(score), font, WHITE, 335, 300)
        draw_text("Press R to play again", font, WHITE, 310, 345)

    pygame.display.update()