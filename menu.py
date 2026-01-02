# menu.py (Final Polish)

import pygame
import math
import random
from settings import FONT_PATH, WHITE, BLACK, BLUE, SCREEN_WIDTH, SCREEN_HEIGHT, GRID_SIZE, BRIGHT_GREEN, DARK_GRAY, RED

class Star:
    """Twinkling star in background"""
    def __init__(self):
        self.x = random.randint(0, SCREEN_WIDTH)
        self.y = random.randint(0, SCREEN_HEIGHT)
        self.size = random.randint(1, 3)
        self.brightness = random.randint(50, 255)
        self.fade_speed = random.randint(1, 3) * (1 if random.random() > 0.5 else -1)
    
    def update(self):
        self.brightness += self.fade_speed
        if self.brightness > 255:
            self.brightness = 255
            self.fade_speed = -self.fade_speed
        elif self.brightness < 50:
            self.brightness = 50
            self.fade_speed = -self.fade_speed
            
    def draw(self, surface):
        # Draw glow
        glow_surf = pygame.Surface((self.size * 4, self.size * 4), pygame.SRCALPHA)
        pygame.draw.circle(glow_surf, (255, 255, 255, 30), (self.size * 2, self.size * 2), self.size * 2)
        surface.blit(glow_surf, (self.x - self.size * 2, self.y - self.size * 2))
        
        # Draw core
        color = (self.brightness, self.brightness, self.brightness)
        pygame.draw.circle(surface, color, (self.x, self.y), self.size)

class FireParticle:
    """Particles for the background Fire Snake"""
    def __init__(self, x, y):
        self.x = x
        self.y = y
        self.size = random.randint(8, 20) # Larger particles for dragon feel
        self.life = random.randint(30, 60)
        self.max_life = self.life
        self.vy = random.uniform(-0.5, -2)  # Slower float up
        self.vx = random.uniform(-0.5, 0.5)
        self.color = random.choice([(255, 50, 0), (255, 100, 0), (200, 0, 0)]) # Darker reds/oranges

    def update(self):
        self.x += self.vx
        self.y += self.vy
        self.life -= 1
        self.size = max(0, self.size - 0.2)
        return self.life > 0

    def draw(self, surface):
        alpha = int(255 * (self.life / self.max_life))
        s = pygame.Surface((int(self.size)*2, int(self.size)*2), pygame.SRCALPHA)
        pygame.draw.circle(s, (*self.color, alpha), (int(self.size), int(self.size)), int(self.size))
        surface.blit(s, (self.x - self.size, self.y - self.size))

class Menu:
    def __init__(self):
        self.font_title = pygame.font.Font(FONT_PATH, 56)
        self.font_option = pygame.font.Font(FONT_PATH, 24)
        self.selected_option = 0
        self.options = [
            "Start Game",
            "Music",
            "Sound",
            "Obstacles",
            "Difficulty",
            "Quit"
        ]
        self.music_on = True
        self.sound_on = True
        self.obstacles_on = True
        self.difficulty_levels = ["Easy", "Normal", "Hard"]
        self.difficulty_index = 1  # Normal
        
        # Background Elements
        self.stars = [Star() for _ in range(50)]
        self.particles = []
        self.snake_path = [] 
        self.snake_head_x = -100
        self.snake_head_y = SCREEN_HEIGHT // 2
        self.snake_target_x = random.randint(0, SCREEN_WIDTH)
        self.snake_target_y = random.randint(0, SCREEN_HEIGHT)
        self.frame_count = 0

    def update_background(self):
        # Update Stars
        for star in self.stars:
            star.update()

        # Move Fire Snake
        dx = self.snake_target_x - self.snake_head_x
        dy = self.snake_target_y - self.snake_head_y
        dist = math.hypot(dx, dy)
        
        if dist < 20:
            self.snake_target_x = random.randint(50, SCREEN_WIDTH-50)
            self.snake_target_y = random.randint(50, SCREEN_HEIGHT-50)
        else:
            speed = 2 # Even slower for majestic feel
            self.snake_head_x += (dx / dist) * speed
            self.snake_head_y += (dy / dist) * speed
        
        # Trail logic
        self.snake_path.append((self.snake_head_x, self.snake_head_y))
        if len(self.snake_path) > 30:
            self.snake_path.pop(0)

        # Spawn fire particles along body
        if self.frame_count % 2 == 0:
            for i, (x, y) in enumerate(self.snake_path):
                if random.random() < 0.2:
                    self.particles.append(FireParticle(x + random.randint(-10, 10), y + random.randint(-10, 10)))

        # Update Particles
        self.particles = [p for p in self.particles if p.update()]
        self.frame_count += 1

    def draw_background(self, surface):
        surface.fill((5, 5, 10)) # Darker blue/black space
        
        # Draw Stars
        for star in self.stars:
            star.draw(surface)

        # Draw Fire Particles
        for p in self.particles:
            p.draw(surface)

        # Draw Fire Snake Head
        # A glowing green/yellow head to lead the fire
        pygame.draw.circle(surface, (50, 255, 50), (int(self.snake_head_x), int(self.snake_head_y)), 15)
        # Eyes
        pygame.draw.circle(surface, BLACK, (int(self.snake_head_x) - 5, int(self.snake_head_y) - 5), 4)
        pygame.draw.circle(surface, BLACK, (int(self.snake_head_x) + 5, int(self.snake_head_y) - 5), 4)

    def draw_options(self, surface):
        start_y = 200
        spacing = 65
        
        for i, option in enumerate(self.options):
            is_selected = (i == self.selected_option)
            
            # Difficulty Slider
            if option == "Difficulty":
                self.draw_difficulty_slider(surface, SCREEN_WIDTH // 2 - 125, start_y + i * spacing, 250, is_selected)
                continue

            center_x = SCREEN_WIDTH // 2
            y = start_y + i * spacing
            box_width = 250
            box_height = 50
            
            # Text Processing
            display_text = option
            if option == "Obstacles":
                display_text = f"Obstacles: {'ON' if self.obstacles_on else 'OFF'}"
            
            # Draw Box
            bg_color = (30, 30, 30) if is_selected else (20, 20, 20)
            border_color = BRIGHT_GREEN if is_selected else (60, 60, 60)
            
            rect = pygame.Rect(center_x - box_width//2, y, box_width, box_height)
            pygame.draw.rect(surface, bg_color, rect, border_radius=8)
            pygame.draw.rect(surface, border_color, rect, width=2, border_radius=8)
            
            # Draw Text
            text_color = WHITE if is_selected else (150, 150, 150)
            text_surf = self.font_option.render(display_text, True, text_color)
            text_rect = text_surf.get_rect(center=rect.center)
            
            # Adjust title for icons
            if option in ["Music", "Sound"]:
                text_rect.centerx -= 15

                # Draw Icon
                icon_x = rect.right - 35
                icon_y = rect.centery
                is_on = self.music_on if option == "Music" else self.sound_on
                color = WHITE if is_selected else (150,150,150)
                
                if option == "Music":
                    self.draw_music_icon(surface, icon_x, icon_y, is_on, color)
                else:
                    self.draw_sound_icon(surface, icon_x, icon_y, is_on, color)

            surface.blit(text_surf, text_rect)

            # Selector Arrow
            if is_selected:
                arrow_x = rect.left - 25 + int(math.sin(self.frame_count * 0.05) * 3)
                arrow_y = rect.centery
                pygame.draw.polygon(surface, BRIGHT_GREEN, [
                    (arrow_x, arrow_y - 6),
                    (arrow_x, arrow_y + 6),
                    (arrow_x + 10, arrow_y)
                ])

    def draw_difficulty_slider(self, surface, x, y, width, is_selected):
        height = 50
        rect = pygame.Rect(x, y, width, height)
        # Background
        pygame.draw.rect(surface, (20, 20, 20), rect, border_radius=8)
        border_color = BRIGHT_GREEN if is_selected else (60, 60, 60)
        pygame.draw.rect(surface, border_color, rect, width=2, border_radius=8)

        levels = ["EASY", "NORM", "HARD"]
        seg_width = (width - 10) // 3
        
        for i, level in enumerate(levels):
            seg_rect = pygame.Rect(x + 5 + i * seg_width, y + 5, seg_width, height - 10)
            
            if self.difficulty_index == i:
                c = (50, 150, 50) if i==0 else (150, 150, 50) if i==1 else (150, 50, 50)
                pygame.draw.rect(surface, c, seg_rect, border_radius=5)
            
            text = self.font_option.render(level, True, WHITE if self.difficulty_index == i else (100,100,100))
            text_rect = text.get_rect(center=seg_rect.center)
            surface.blit(text, text_rect)

    def draw_music_icon(self, surface, x, y, is_on, color):
        pygame.draw.circle(surface, color, (x-4, y+4), 4)
        pygame.draw.line(surface, color, (x, y+4), (x, y-6), 2)
        pygame.draw.line(surface, color, (x, y-6), (x+4, y-4), 2)
        if not is_on:
             pygame.draw.line(surface, RED, (x-8, y-4), (x+6, y+6), 2)

    def draw_sound_icon(self, surface, x, y, is_on, color):
        pygame.draw.polygon(surface, color, [(x-4, y), (x, y-5), (x, y+5)])
        pygame.draw.rect(surface, color, (x-7, y-2, 3, 4))
        if not is_on:
             pygame.draw.line(surface, RED, (x-8, y-4), (x+6, y+6), 2)

    def draw_title(self, surface):
        # Draw Title with stylized Snake Head (Programmatic)
        
        # Head
        # Head
        head_x, head_y = SCREEN_WIDTH//2 - 140, 85
        
        # Draw a more organic snake head shape (Viper style)
        head_color = BRIGHT_GREEN
        # Points for a viper-like head shape
        head_poly = [
            (head_x, head_y + 25),          # Snout
            (head_x - 20, head_y - 5),      # Left Jaw
            (head_x - 12, head_y - 20),     # Back Left
            (head_x + 12, head_y - 20),     # Back Right
            (head_x + 20, head_y - 5)       # Right Jaw
        ]
        pygame.draw.polygon(surface, head_color, head_poly)
        
        # Eyes (Angled for aggressive look)
        eye_color = BLACK
        pygame.draw.polygon(surface, eye_color, [(head_x - 15, head_y - 8), (head_x - 5, head_y + 2), (head_x - 8, head_y - 12)])
        pygame.draw.polygon(surface, eye_color, [(head_x + 15, head_y - 8), (head_x + 5, head_y + 2), (head_x + 8, head_y - 12)])
        
        # Pupils (slits)
        pygame.draw.line(surface, WHITE, (head_x - 10, head_y - 5), (head_x - 10, head_y - 1), 2)
        pygame.draw.line(surface, WHITE, (head_x + 10, head_y - 5), (head_x + 10, head_y - 1), 2)

        # Tongue (Forked)
        tongue_start = (head_x, head_y + 25)
        pygame.draw.lines(surface, RED, False, [
            (tongue_start[0] - 5, tongue_start[1] + 15), 
            tongue_start, 
            (tongue_start[0] + 5, tongue_start[1] + 15)
        ], 2)
        
        # Text
        title = self.font_title.render("SNAKE GAME", True, BRIGHT_GREEN)
        shadow = self.font_title.render("SNAKE GAME", True, (0, 50, 0))
        surface.blit(shadow, (SCREEN_WIDTH//2 - 90 + 3, 60 + 3)) 
        surface.blit(title, (SCREEN_WIDTH//2 - 90, 60))


    def draw(self, surface):
        self.update_background()
        self.draw_background(surface)
        self.draw_title(surface)
        self.draw_options(surface)
        pygame.display.flip()

    def handle_input(self):
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                return "quit"
            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_UP:
                    self.selected_option = (self.selected_option - 1) % len(self.options)
                elif event.key == pygame.K_DOWN:
                    self.selected_option = (self.selected_option + 1) % len(self.options)
                
                # Handling Left/Right for toggles
                elif event.key in [pygame.K_LEFT, pygame.K_RIGHT]:
                    opt = self.options[self.selected_option]
                    if opt == "Difficulty":
                        change = -1 if event.key == pygame.K_LEFT else 1
                        self.difficulty_index = (self.difficulty_index + change) % 3
                    elif opt == "Obstacles":
                        self.obstacles_on = not self.obstacles_on
                    elif opt == "Music":
                        self.music_on = not self.music_on
                        pygame.mixer.music.set_volume(1 if self.music_on else 0)
                    elif opt == "Sound":
                        self.sound_on = not self.sound_on
                        
                elif event.key == pygame.K_RETURN:
                    return self.select()
        return None

    def select(self):
        option = self.options[self.selected_option]
        if option == "Start Game":
            return "start"
        elif option == "Music":
            self.music_on = not self.music_on
            pygame.mixer.music.set_volume(1 if self.music_on else 0)
        elif option == "Sound":
            self.sound_on = not self.sound_on
        elif option == "Quit":
            return "quit"
        elif option == "Obstacles":
            self.obstacles_on = not self.obstacles_on
        return None

    def get_settings(self):
        return {
            "fps": {
                "Easy": 8,
                "Normal": 12,
                "Hard": 16
            }[self.difficulty_levels[self.difficulty_index]],
            "obstacles": self.obstacles_on,
            "difficulty": self.difficulty_levels[self.difficulty_index],
            "music_on": self.music_on,
            "sound_on": self.sound_on
        }