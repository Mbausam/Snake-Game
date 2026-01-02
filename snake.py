# snake.py (upgraded with visuals)

import pygame
import math
from settings import GRID_SIZE, BRIGHT_GREEN, MID_GREEN, DARK_GREEN_GRADIENT, LERP_SPEED, IMAGE_SNAKE_HEAD

class Snake:
    def __init__(self):
        self.body = [(10, 10), (9, 10), (8, 10)]
        self.direction = (1, 0)  # moving right
        self.grow = False
        self.visual_positions = []  # For smooth LERP movement
        self.move_progress = 0  # 0 to 1, tracks interpolation
        
        # Load snake head image
        try:
            self.head_image = pygame.image.load(IMAGE_SNAKE_HEAD)
            self.head_image = pygame.transform.scale(self.head_image, (GRID_SIZE, GRID_SIZE))
        except:
            self.head_image = None  # Fallback to drawing

    def move(self):
        head_x, head_y = self.body[0]
        dir_x, dir_y = self.direction
        new_head = (head_x + dir_x, head_y + dir_y)
        self.body.insert(0, new_head)
        if not self.grow:
            self.body.pop()
        else:
            self.grow = False
        
        # Reset move progress for smooth animation
        self.move_progress = 0

    def change_direction(self, new_dir):
        opposite = (-self.direction[0], -self.direction[1])
        if new_dir != opposite:
            self.direction = new_dir

    def draw(self, surface):
        """Draw snake with smooth interpolation, gradient, and rounded segments"""
        # Update movement progress for smooth animation
        self.move_progress = min(1.0, self.move_progress + LERP_SPEED)
        
        # Draw body segments with gradient
        for i, segment in enumerate(self.body):
            # Calculate interpolated position
            if i == 0 and len(self.body) > 1:
                # Interpolate head between current and previous position
                prev_x, prev_y = self.body[1]
                curr_x, curr_y = segment
                lerp_x = prev_x + (curr_x - prev_x) * self.move_progress
                lerp_y = prev_y + (curr_y - prev_y) * self.move_progress
            else:
                lerp_x, lerp_y = segment
            
            pixel_x = lerp_x * GRID_SIZE
            pixel_y = lerp_y * GRID_SIZE
            
            # Gradient color based on position in body
            if i == 0:
                # Head - brightest
                color = BRIGHT_GREEN
            else:
                # Body - gradient from mid to dark
                t = min(i / max(len(self.body) - 1, 1), 1)
                color = (
                    int(MID_GREEN[0] + (DARK_GREEN_GRADIENT[0] - MID_GREEN[0]) * t),
                    int(MID_GREEN[1] + (DARK_GREEN_GRADIENT[1] - MID_GREEN[1]) * t),
                    int(MID_GREEN[2] + (DARK_GREEN_GRADIENT[2] - MID_GREEN[2]) * t),
                )
            
            # Draw rounded segment
            center_x = int(pixel_x + GRID_SIZE // 2)
            center_y = int(pixel_y + GRID_SIZE // 2)
            radius = GRID_SIZE // 2
            
            # Main circle for rounded look
            pygame.draw.circle(surface, color, (center_x, center_y), radius)
            
            # Draw head image if available
            if i == 0 and self.head_image:
                # Rotate head image based on direction
                angle = 0
                if self.direction == (0, -1):  # Up
                    angle = 90
                elif self.direction == (0, 1):  # Down
                    angle = -90
                elif self.direction == (-1, 0):  # Left
                    angle = 180
                
                rotated_head = pygame.transform.rotate(self.head_image, angle)
                head_rect = rotated_head.get_rect(center=(center_x, center_y))
                surface.blit(rotated_head, head_rect)
            
            # Connect segments with rectangles for smooth body
            if i < len(self.body) - 1:
                next_seg = self.body[i + 1]
                next_x = next_seg[0] * GRID_SIZE + GRID_SIZE // 2
                next_y = next_seg[1] * GRID_SIZE + GRID_SIZE // 2
                
                # Draw line between segments
                pygame.draw.line(surface, color, (center_x, center_y), (next_x, next_y), GRID_SIZE)

    def collide_with_self(self):
        return self.body[0] in self.body[1:]

    def collide_with_wall(self, grid_width, grid_height):
        x, y = self.body[0]
        return not (0 <= x < grid_width and 0 <= y < grid_height)

    def eat(self):
        self.grow = True
