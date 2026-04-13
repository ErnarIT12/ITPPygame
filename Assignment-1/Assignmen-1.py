import math
import random
from array import array
from pathlib import Path

import pygame


pygame.mixer.pre_init(44100, -16, 1, 512)
pygame.init()


# Window settings
SCREEN_WIDTH = 800
SCREEN_HEIGHT = 600
FPS = 60

# Colors
WHITE = (245, 245, 245)
BLACK = (20, 20, 20)
BLUE = (60, 120, 220)
GREEN = (60, 180, 90)
GOLD = (240, 190, 60)
RED = (220, 70, 70)
PURPLE = (150, 90, 210)

# Highscore file
BASE_DIR = Path(__file__).resolve().parent
HIGHSCORE_FILE = BASE_DIR / "highscore.txt"

# Screen and fonts
screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT))
pygame.display.set_caption("Catch the Falling Objects")
clock = pygame.time.Clock()
font = pygame.font.SysFont("Arial", 28)
big_font = pygame.font.SysFont("Arial", 48, bold=True)


def make_sound(frequency, duration_ms, volume=0.35):
    """Create a simple sound without external audio files."""
    if not pygame.mixer.get_init():
        return None

    sample_rate = 44100
    sample_count = int(sample_rate * duration_ms / 1000)
    samples = array("h")

    for i in range(sample_count):
        wave = math.sin(2 * math.pi * frequency * i / sample_rate)
        samples.append(int(32767 * volume * wave))

    return pygame.mixer.Sound(buffer=samples.tobytes())


catch_sound = make_sound(900, 100)
miss_sound = make_sound(250, 150)
game_over_sound = make_sound(140, 500)


def play_sound(sound):
    if sound:
        sound.play()


def load_highscore():
    """Read the saved highscore from a text file."""
    try:
        return int(HIGHSCORE_FILE.read_text(encoding="utf-8").strip() or "0")
    except (FileNotFoundError, ValueError):
        return 0


def save_highscore(score):
    """Save the highscore to a text file."""
    HIGHSCORE_FILE.write_text(str(score), encoding="utf-8")


# Different object types for bonus points
OBJECT_TYPES = [
    {"name": "apple", "color": GREEN, "points": 1, "life_change": 0},
    {"name": "coin", "color": GOLD, "points": 3, "life_change": 0},
    {"name": "bomb", "color": RED, "points": 0, "life_change": -1},
    {"name": "heart", "color": PURPLE, "points": 1, "life_change": 1},
]


# Game state dictionary
game_state = {
    "score": 0,
    "lives": 3,
    "level": 1,
    "fall_speed": 4,
    "game_over": False,
    "highscore": load_highscore(),
}


# Basket settings
basket_width = 120
basket_height = 20
basket_x = SCREEN_WIDTH // 2 - basket_width // 2
basket_y = SCREEN_HEIGHT - 50
basket_speed = 8

# Falling objects list
falling_objects = []
spawn_timer = 0
spawn_delay = 35


def create_object():
    """Create one falling object and return it as a dictionary."""
    object_type = random.choice(OBJECT_TYPES)

    return {
        "x": random.randint(20, SCREEN_WIDTH - 20),
        "y": -20,
        "size": random.randint(20, 30),
        "color": object_type["color"],
        "points": object_type["points"],
        "life_change": object_type["life_change"],
        "name": object_type["name"],
    }


def reset_game():
    """Reset all game values for a new game."""
    global basket_x, falling_objects, spawn_timer

    game_state["score"] = 0
    game_state["lives"] = 3
    game_state["level"] = 1
    game_state["fall_speed"] = 4
    game_state["game_over"] = False

    basket_x = SCREEN_WIDTH // 2 - basket_width // 2
    falling_objects = []
    spawn_timer = 0


running = True

while running:
    clock.tick(FPS)

    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False

        if game_state["game_over"] and event.type == pygame.KEYDOWN:
            if event.key == pygame.K_r:
                reset_game()
            elif event.key == pygame.K_q:
                running = False

    if not game_state["game_over"]:
        # Basket movement
        keys = pygame.key.get_pressed()
        if keys[pygame.K_LEFT]:
            basket_x -= basket_speed
        if keys[pygame.K_RIGHT]:
            basket_x += basket_speed

        # Keep basket inside the screen
        if basket_x < 0:
            basket_x = 0
        elif basket_x + basket_width > SCREEN_WIDTH:
            basket_x = SCREEN_WIDTH - basket_width

        # Spawn objects
        spawn_timer += 1
        if spawn_timer >= spawn_delay:
            falling_objects.append(create_object())
            spawn_timer = 0

        remaining_objects = []

        # Move objects and check catch/miss
        for obj in falling_objects:
            obj["y"] += game_state["fall_speed"]

            caught = (
                obj["y"] + obj["size"] >= basket_y
                and basket_x <= obj["x"] <= basket_x + basket_width
            )

            if caught:
                game_state["score"] += obj["points"]
                game_state["lives"] += obj["life_change"]

                if obj["life_change"] < 0:
                    play_sound(miss_sound)
                else:
                    play_sound(catch_sound)

                if game_state["lives"] <= 0:
                    game_state["game_over"] = True
                    play_sound(game_over_sound)
                else:
                    # Difficulty increases every 5 points
                    game_state["level"] = game_state["score"] // 5 + 1
                    game_state["fall_speed"] = 4 + (game_state["level"] - 1)

            elif obj["y"] > SCREEN_HEIGHT:
                # Missing objects does not remove life now.
                pass
            else:
                remaining_objects.append(obj)

        falling_objects = remaining_objects

        # Update highscore
        if game_state["score"] > game_state["highscore"]:
            game_state["highscore"] = game_state["score"]
            save_highscore(game_state["highscore"])

    # Draw everything
    screen.fill(WHITE)

    # Basket
    pygame.draw.rect(screen, BLUE, (basket_x, basket_y, basket_width, basket_height))

    # Objects
    for obj in falling_objects:
        pygame.draw.circle(screen, obj["color"], (obj["x"], obj["y"]), obj["size"] // 2)

    # UI text
    score_text = font.render(f"Score: {game_state['score']}", True, BLACK)
    lives_text = font.render(f"Lives: {game_state['lives']}", True, BLACK)
    level_text = font.render(f"Level: {game_state['level']}", True, BLACK)
    record_text = font.render(f"Record: {game_state['highscore']}", True, BLACK)
    info_text = font.render("Green +1 | Gold +3 | Purple +life | Red bomb -life", True, BLACK)

    screen.blit(score_text, (20, 20))
    screen.blit(lives_text, (20, 55))
    screen.blit(level_text, (20, 90))
    screen.blit(record_text, (20, 125))
    screen.blit(info_text, (20, 160))

    # Game Over screen
    if game_state["game_over"]:
        game_over_text = big_font.render("Game Over", True, RED)
        final_score_text = font.render(f"Final Score: {game_state['score']}", True, BLACK)
        restart_text = font.render("Press R to Restart or Q to Quit", True, BLACK)

        screen.blit(game_over_text, (SCREEN_WIDTH // 2 - 130, 240))
        screen.blit(final_score_text, (SCREEN_WIDTH // 2 - 100, 310))
        screen.blit(restart_text, (SCREEN_WIDTH // 2 - 190, 360))

    pygame.display.update()


pygame.quit()
