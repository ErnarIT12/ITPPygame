import pygame
import random

# Initialize PyGame
pygame.init()

# --- Constants ---
SCREEN_WIDTH = 800
SCREEN_HEIGHT = 600

WHITE = (255, 255, 255)
BLACK = (0, 0, 0)
RED = (220, 50, 50)
GREEN = (50, 180, 50)
BLUE = (50, 100, 220)
YELLOW = (240, 200, 50)

COLORS = [RED, GREEN, BLUE, YELLOW]

# --- Game State ---
game_state = {
    "score": 0,
    "lives": 4,
    "level": 1,
    "game_over": False,
    "fall_speed": 3
}

# --- Player basket settings ---
basket_width = 120
basket_height = 20
basket_x = SCREEN_WIDTH // 2 - basket_width // 2
basket_y = SCREEN_HEIGHT - 50
basket_speed = 8

# --- Falling objects ---
falling_objects = []

# --- Screen setup ---
screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT))
pygame.display.set_caption("Catch the Falling Objects")
clock = pygame.time.Clock()
font = pygame.font.SysFont("Arial", 28)
big_font = pygame.font.SysFont("Arial", 48)

frame_count = 0
spawn_rate = 30


def create_object() -> dict:
    size = random.randint(20, 35)
    new_object = {
        "x": random.randint(0, SCREEN_WIDTH - size),
        "y": 0,
        "color": random.choice(COLORS),
        "size": size
    }
    return new_object


def reset_game():
    global basket_x, falling_objects, frame_count

    game_state["score"] = 0
    game_state["lives"] = 3
    game_state["level"] = 1
    game_state["game_over"] = False
    game_state["fall_speed"] = 3

    basket_x = SCREEN_WIDTH // 2 - basket_width // 2
    falling_objects = []
    frame_count = 0


running = True

while running:
    clock.tick(60)

    if not game_state["game_over"]:
        # --- Events ---
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False

        # --- Keyboard input ---
        keys = pygame.key.get_pressed()
        if keys[pygame.K_LEFT]:
            basket_x -= basket_speed
        if keys[pygame.K_RIGHT]:
            basket_x += basket_speed

        # keep basket inside screen
        if basket_x < 0:
            basket_x = 0
        elif basket_x + basket_width > SCREEN_WIDTH:
            basket_x = SCREEN_WIDTH - basket_width

        # --- Spawn objects ---
        frame_count += 1
        if frame_count % spawn_rate == 0:
            falling_objects.append(create_object())

        # --- Move objects and check collisions ---
        remaining_objects = []

        for obj in falling_objects:
            obj["y"] += game_state["fall_speed"]

            # object caught
            if (
                obj["y"] + obj["size"] >= basket_y
                and basket_x <= obj["x"] <= basket_x + basket_width
            ):
                game_state["score"] += 1

                # difficulty increases every 5 points
                game_state["level"] = game_state["score"] // 5 + 1
                game_state["fall_speed"] = 3 + (game_state["level"] - 1)

            # object missed
            elif obj["y"] > SCREEN_HEIGHT:
                game_state["lives"] -= 1
                if game_state["lives"] <= 0:
                    game_state["game_over"] = True
            else:
                remaining_objects.append(obj)

        falling_objects = remaining_objects

        # --- Draw everything ---
        screen.fill(WHITE)

        # basket
        pygame.draw.rect(screen, BLUE, (basket_x, basket_y, basket_width, basket_height))

        # falling objects
        for obj in falling_objects:
            pygame.draw.circle(
                screen,
                obj["color"],
                (obj["x"], obj["y"]),
                obj["size"] // 2
            )

        # texts
        score_text = font.render(f"Score: {game_state['score']}", True, BLACK)
        lives_text = font.render(f"Lives: {game_state['lives']}", True, BLACK)
        level_text = font.render(f"Level: {game_state['level']}", True, BLACK)

        screen.blit(score_text, (20, 20))
        screen.blit(lives_text, (20, 60))
        screen.blit(level_text, (20, 100))

    else:
        # --- Game Over screen ---
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False
            elif event.type == pygame.KEYDOWN:
                if event.key == pygame.K_r:
                    reset_game()
                elif event.key == pygame.K_q:
                    running = False

        screen.fill(WHITE)

        game_over_text = big_font.render("Game Over", True, RED)
        final_score_text = font.render(f"Final Score: {game_state['score']}", True, BLACK)
        restart_text = font.render("Press R to Restart or Q to Quit", True, BLACK)

        screen.blit(game_over_text, (SCREEN_WIDTH // 2 - 120, 220))
        screen.blit(final_score_text, (SCREEN_WIDTH // 2 - 90, 290))
        screen.blit(restart_text, (SCREEN_WIDTH // 2 - 170, 340))

    pygame.display.update()

pygame.quit()