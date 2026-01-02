# settings.py

SCREEN_WIDTH = 600
SCREEN_HEIGHT = 600
GRID_SIZE = 20
GRID_WIDTH = SCREEN_WIDTH // GRID_SIZE
GRID_HEIGHT = SCREEN_HEIGHT // GRID_SIZE

FPS = 10  # will increase with difficulty

# Colors (R, G, B)
BLACK = (0, 0, 0)
WHITE = (255, 255, 255)
GREEN = (0, 255, 0)
RED = (255, 0, 0)
GRAY = (40, 40, 40)
DARK_GRAY = (20, 20, 20)
BLUE = (0, 0, 255)

# Snake gradient colors
BRIGHT_GREEN = (0, 255, 0)
MID_GREEN = (0, 200, 0)
DARK_GREEN_GRADIENT = (0, 150, 0)

# Animation constants
LERP_SPEED = 0.3  # How fast snake interpolates between positions
FADE_DURATION = 500  # Game over fade-in duration in ms

# Assets paths
FONT_PATH = "assets/fonts/arcade.ttf"
SOUND_EAT = "assets/sounds/eat.wav"
SOUND_CRASH = "assets/sounds/crash.wav"
SOUND_BUZZ = "assets/sounds/buzz.wav"
MUSIC_BG = "assets/sounds/bg_music.mp3"

# Image assets
IMAGE_SNAKE_HEAD = "assets/images/snake_head.png"
IMAGE_FOOD = "assets/images/food.png"
IMAGE_BIG_FOOD = "assets/images/big_food.png"

