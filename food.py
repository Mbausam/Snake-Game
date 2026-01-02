# food.py (upgraded with texture)

import pygame
import random
from settings import GRID_SIZE, RED, GRID_WIDTH, GRID_HEIGHT, IMAGE_FOOD

class Food:
    def __init__(self, snake_body, obstacles=[]):
        self.position = self.random_position(snake_body, obstacles)
        
        # Load food image
        try:
            self.image = pygame.image.load(IMAGE_FOOD)
            self.image = pygame.transform.scale(self.image, (GRID_SIZE, GRID_SIZE))
        except:
            self.image = None  # Fallback to drawing

    def random_position(self, snake_body, obstacles):
        while True:
            pos = (
                random.randint(1, GRID_WIDTH - 2) * GRID_SIZE,
                random.randint(1, GRID_HEIGHT - 2) * GRID_SIZE
            )
            # Convert snake body positions to pixel coordinates for comparison
            snake_pixels = [(x*GRID_SIZE, y*GRID_SIZE) for x, y in snake_body]
            if pos not in snake_pixels and pos not in obstacles:
                return pos

    def draw(self, surface):
        if self.image:
            # Draw the loaded image, slightly larger than grid
            center = (self.position[0] + GRID_SIZE//2, self.position[1] + GRID_SIZE//2)
            rect = self.image.get_rect(center=center)
            # inflated slightly
            surface.blit(self.image, rect)
        else:
            # Fallback: draw as before but larger
            center_x = self.position[0] + GRID_SIZE // 2
            center_y = self.position[1] + GRID_SIZE // 2
            radius = int(GRID_SIZE * 0.6) # Slightly larger than half grid
            
            pygame.draw.circle(surface, RED, (center_x, center_y), radius)
            # Highlight
            pygame.draw.circle(surface, (255, 100, 100), (center_x - 4, center_y - 4), radius // 3)