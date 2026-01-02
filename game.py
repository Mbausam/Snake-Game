# game.py (corrected)

import pygame
import random
import os
import math
from settings import *
from snake import Snake
from food import Food
from utils import draw_centered_text, draw_text_with_glow, draw_rounded_rect, create_fade_surface

BLACK = (0, 0, 0)
GRAY = (120, 120, 120)
DARK_GREEN = (0, 100, 0)


class Particle:
    """Particle for visual effects"""
    def __init__(self, x, y, vx, vy, color):
        self.x = x
        self.y = y
        self.vx = vx
        self.vy = vy
        self.color = color
        self.lifetime = 30  # frames
        self.age = 0
    
    def update(self):
        self.x += self.vx
        self.y += self.vy
        self.vy += 0.2  # gravity
        self.age += 1
        return self.age < self.lifetime
    
    def draw(self, surface):
        alpha = int(255 * (1 - self.age / self.lifetime))
        radius = max(1, int(4 * (1 - self.age / self.lifetime)))
        pygame.draw.circle(surface, self.color, (int(self.x), int(self.y)), radius)


class BigFood:
    def __init__(self, grid_size, difficulty):
        self.grid_size = grid_size
        self.active = False
        self.position = None
        self.spawn_time = None
        self.difficulty = difficulty
        self.durations = {
            "Easy": 7000,
            "Normal": 5000,
            "Hard": 2500
        }
        self.base_radius = int(grid_size * 1.2)
        self.radius = self.base_radius
        self.particles = []  # For burst effect
        
        # Load big food image if available
        try:
            self.image = pygame.image.load(IMAGE_BIG_FOOD)
            self.original_image = pygame.transform.scale(self.image, (grid_size * 2, grid_size * 2))
        except:
            self.image = None

    def spawn(self, snake_positions, obstacle_positions):
        while True:
            x = random.randint(1, SCREEN_WIDTH // self.grid_size - 2) * self.grid_size
            y = random.randint(1, SCREEN_HEIGHT // self.grid_size - 2) * self.grid_size
            pos = (x, y)
            if pos not in snake_positions and pos not in obstacle_positions:
                self.position = pos
                self.spawn_time = pygame.time.get_ticks()
                self.active = True
                break

    def update(self):
        if self.active and pygame.time.get_ticks() - self.spawn_time > self.durations[self.difficulty]:
            self.active = False
            self.position = None
        
        # Update particles
        self.particles = [p for p in self.particles if p.update()]

    def create_particle_burst(self, x, y):
        """Create particle burst at given position"""
        import math
        for i in range(12):
            angle = (i / 12) * 2 * math.pi
            speed = random.uniform(2, 4)
            vx = math.cos(angle) * speed
            vy = math.sin(angle) * speed
            color = random.choice([(255, 215, 0), (255, 255, 0), (255, 200, 50)])
            self.particles.append(Particle(x, y, vx, vy, color))

    def draw(self, surface):
        # Draw particles first (behind big food)
        for particle in self.particles:
            particle.draw(surface)
        
        if self.active and self.position:
            current_time = pygame.time.get_ticks()
            center = (self.position[0] + self.grid_size // 2,
                     self.position[1] + self.grid_size // 2)
            
            # Pulse animation using sin wave
            pulse_scale = 1.0 + 0.15 * math.sin(current_time * 0.005)
            self.radius = int(self.base_radius * pulse_scale)
            
            # Draw glow rings (multiple layers for glow effect)
            for i in range(3):
                glow_radius = self.radius + (i + 1) * 8
                glow_alpha = 60 - (i * 20)  # Fade out
                glow_surface = pygame.Surface((glow_radius * 2, glow_radius * 2), pygame.SRCALPHA)
                pygame.draw.circle(glow_surface, (255, 215, 0, glow_alpha), 
                                 (glow_radius, glow_radius), glow_radius)
                surface.blit(glow_surface, 
                           (center[0] - glow_radius, center[1] - glow_radius))
            
            # Draw the big food
            if self.image:
                # Scale image with pulse
                scaled_size = int(self.grid_size * 2 * pulse_scale)
                scaled_image = pygame.transform.scale(self.original_image, 
                                                     (scaled_size, scaled_size))
                image_rect = scaled_image.get_rect(center=center)
                surface.blit(scaled_image, image_rect)
            else:
                # Fallback: draw golden circle
                pygame.draw.circle(surface, (255, 215, 0), center, self.radius)
                # Add star pattern
                for i in range(5):
                    angle = i * (2 * math.pi / 5)
                    offset_x = int(self.radius * 0.8 * math.cos(angle))
                    offset_y = int(self.radius * 0.8 * math.sin(angle))
                    mark_pos = (center[0] + offset_x, center[1] + offset_y)
                    pygame.draw.circle(surface, (255, 255, 255), mark_pos, 3)


class Game:
    def __init__(self):
        pygame.mixer.init()
        self.screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT))
        pygame.display.set_caption("Snake Game")
        self.clock = pygame.time.Clock()
        self.font = pygame.font.Font(FONT_PATH, 24)

        self.snake = Snake()
        self.food = Food(self.snake.body, [])
        self.score = 0
        self.high_score = self.load_high_score()
        self.food_eaten = 0
        self.running = True

        self.use_obstacles = True  # This will be overridden by menu setting
        self.obstacles = []
        self.difficulty = "Normal"  # This will be overridden by menu setting
        self.big_food = BigFood(GRID_SIZE, self.difficulty)

        self.reset()  # Call reset to initialize obstacles

        # Sounds
        self.eat_sound = pygame.mixer.Sound(SOUND_EAT)
        self.crash_sound = pygame.mixer.Sound(SOUND_CRASH)
        self.buzz_sound = pygame.mixer.Sound(SOUND_BUZZ)
        
        self.music_on = True
        self.sound_on = True

        # Music
        pygame.mixer.music.load(MUSIC_BG)
        pygame.mixer.music.play(-1)

    def generate_obstacles(self):
        obstacles = []
        grid_width = SCREEN_WIDTH // GRID_SIZE
        grid_height = SCREEN_HEIGHT // GRID_SIZE

        # More natural looking obstacles - create some "rocks" in the play area
        # These are small clusters of blocks rather than full walls
        rock_patterns = [
            # Top left rock cluster
            [(3, 3), (4, 3), (3, 4), (4, 4), (5, 4), (4, 5)],

            # Bottom right rock cluster
            [(grid_width - 5, grid_height - 5), (grid_width - 4, grid_height - 5),
             (grid_width - 5, grid_height - 4), (grid_width - 6, grid_height - 4)],

            # Center obstacle (small wall with gap)
            [(grid_width // 2, grid_height // 2 - 2), (grid_width // 2, grid_height // 2 - 1),
             (grid_width // 2, grid_height // 2 + 1), (grid_width // 2, grid_height // 2 + 2)],

            # Top right single rock
            [(grid_width - 3, 3), (grid_width - 4, 3), (grid_width - 3, 4)],

            # Bottom left single rock
            [(3, grid_height - 4), (4, grid_height - 4), (3, grid_height - 3)]
        ]

        for pattern in rock_patterns:
            for x, y in pattern:
                obstacles.append((x * GRID_SIZE, y * GRID_SIZE))

        return obstacles

    def reset(self):
        self.snake = Snake()
        self.obstacles = self.generate_obstacles() if self.use_obstacles else []
        self.food = Food(self.snake.body, self.obstacles)
        self.score = 0
        self.food_eaten = 0
        self.big_food = BigFood(GRID_SIZE, self.difficulty)

    def handle_input(self):
        keys = pygame.key.get_pressed()
        if keys[pygame.K_UP] or keys[pygame.K_w]:
            self.snake.change_direction((0, -1))
        elif keys[pygame.K_DOWN] or keys[pygame.K_s]:
            self.snake.change_direction((0, 1))
        elif keys[pygame.K_LEFT] or keys[pygame.K_a]:
            self.snake.change_direction((-1, 0))
        elif keys[pygame.K_RIGHT] or keys[pygame.K_d]:
            self.snake.change_direction((1, 0))


    def set_audio_settings(self, music_on, sound_on):
        self.music_on = music_on
        self.sound_on = sound_on
        
        if self.music_on:
             pygame.mixer.music.set_volume(1.0)
             if not pygame.mixer.music.get_busy():
                 pygame.mixer.music.play(-1)
        else:
             pygame.mixer.music.set_volume(0)

    def update(self):
        self.snake.move()
        
        # Grid dimensions for collision
        grid_width = SCREEN_WIDTH // GRID_SIZE
        grid_height = SCREEN_HEIGHT // GRID_SIZE
        
        # Check Wall Collision
        if self.snake.collide_with_wall(grid_width, grid_height):
            if self.sound_on: self.crash_sound.play()
            return "game_over"
            
        # Check Self Collision
        if self.snake.collide_with_self():
            if self.sound_on: self.crash_sound.play()
            return "game_over"

        # Check Obstacle Collision
        head_grid = self.snake.body[0]
        head_pixel = (head_grid[0] * GRID_SIZE, head_grid[1] * GRID_SIZE)
        
        if self.use_obstacles and head_pixel in self.obstacles:
            if self.sound_on: self.crash_sound.play()
            return "game_over"
            
        # Check Food Collision
        if head_pixel == self.food.position:
            self.snake.eat()
            self.score += 10
            self.food_eaten += 1
            if self.sound_on: self.eat_sound.play()
            
            # Re-spawn food
            self.food = Food(self.snake.body, self.obstacles)
            
            # Chance to spawn Big Food
            if self.food_eaten % 5 == 0:
                # Convert obstacles from pixels to grid for spawn logic if needed, 
                # but BigFood.spawn handles pixel checks internally against passed positions
                # We need to pass obstacles. 
                # BigFood.spawn expects lists of positions. 
                # Snake body is grid, Obstacles are pixels.
                # BigFood.spawn converts internally? 
                snake_pixels = [(x*GRID_SIZE, y*GRID_SIZE) for x, y in self.snake.body]
                self.big_food.spawn(snake_pixels, self.obstacles)
        
        # Update Big Food
        self.big_food.update()
        
        # Check Big Food Collision
        if self.big_food.active and self.big_food.position:
            # Check collision (Circle vs Square/Point)
            # Big Food center
            bf_center = (self.big_food.position[0] + self.big_food.grid_size // 2,
                         self.big_food.position[1] + self.big_food.grid_size // 2)
            # Snake head center
            head_center = (head_pixel[0] + GRID_SIZE // 2, head_pixel[1] + GRID_SIZE // 2)
            
            dx = head_center[0] - bf_center[0]
            dy = head_center[1] - bf_center[1]
            dist = math.hypot(dx, dy)
            
            # Allow collision if Snake Head "touches" Big Food Body
            # Snake Radius approx GRID_SIZE/2
            # Big Food Radius approx GRID_SIZE * 1.2 * pulse_scale (avg 1.0)
            if dist < (GRID_SIZE / 2 + self.big_food.radius): 
                # Score based on difficulty
                points = {"Easy": 30, "Normal": 40, "Hard": 50}.get(self.difficulty, 50)
                self.score += points
                self.big_food.active = False
                self.big_food.create_particle_burst(*head_pixel)
                if self.sound_on: self.eat_sound.play()

        # Update High Score
        if self.score > self.high_score:
            self.high_score = self.score
            self.save_high_score()
            
        return None

    def draw_game_elements(self):
        """Draws all game elements to self.screen without flipping display"""
        self.screen.fill(BLACK)
        self.draw_grid()

        if self.use_obstacles:
            for obs in self.obstacles:
                # Draw Asteroid/Space Rock style obstacles
                center_x = obs[0] + GRID_SIZE // 2
                center_y = obs[1] + GRID_SIZE // 2
                
                # Base rock
                pygame.draw.circle(self.screen, (100, 100, 110), (center_x, center_y), GRID_SIZE // 2 + 2)
                # Shading
                pygame.draw.circle(self.screen, (80, 80, 90), (center_x - 2, center_y + 2), GRID_SIZE // 2 - 2)
                # Craters (details)
                pygame.draw.circle(self.screen, (60, 60, 70), (center_x - 4, center_y - 2), 3)
                pygame.draw.circle(self.screen, (60, 60, 70), (center_x + 3, center_y + 4), 2)

        self.food.draw(self.screen)
        self.big_food.draw(self.screen)
        self.snake.draw(self.screen)
        self.draw_score()

    def draw_grid(self):
        # Draw faint grid lines
        for x in range(0, SCREEN_WIDTH, GRID_SIZE):
            pygame.draw.line(self.screen, (20, 20, 20), (x, 0), (x, SCREEN_HEIGHT))
        for y in range(0, SCREEN_HEIGHT, GRID_SIZE):
            pygame.draw.line(self.screen, (20, 20, 20), (0, y), (SCREEN_WIDTH, y))

    def draw_score(self):
        # Draw Score with "HUD" style
        # Background pill for Score
        score_text = self.font.render(f"SCORE: {self.score}", True, (50, 255, 50)) # Hacker Green
        bg_width = score_text.get_width() + 30
        bg_height = score_text.get_height() + 10
        
        # Transparent background for score
        s = pygame.Surface((bg_width, bg_height), pygame.SRCALPHA)
        pygame.draw.rect(s, (0, 0, 0, 150), (0, 0, bg_width, bg_height), border_radius=15)
        pygame.draw.rect(s, (50, 255, 50), (0, 0, bg_width, bg_height), width=2, border_radius=15)
        
        self.screen.blit(s, (10, 10))
        self.screen.blit(score_text, (25, 15))
        
        # High Score
        hs_text = self.font.render(f"HIGH: {self.high_score}", True, (200, 200, 255))
        hs_bg_w = hs_text.get_width() + 30
        
        hs_s = pygame.Surface((hs_bg_w, bg_height), pygame.SRCALPHA)
        pygame.draw.rect(hs_s, (0, 0, 0, 150), (0, 0, hs_bg_w, bg_height), border_radius=15)
        pygame.draw.rect(hs_s, (100, 100, 200), (0, 0, hs_bg_w, bg_height), width=2, border_radius=15)
        
        hs_check_x = SCREEN_WIDTH - hs_bg_w - 10
        self.screen.blit(hs_s, (hs_check_x, 10))
        self.screen.blit(hs_text, (hs_check_x + 15, 15))

        # Pause Hint (HUD Style - Neon Yellow)
        # Using same font family but slightly smaller
        pause_font = pygame.font.Font(FONT_PATH, 20)
        pause_text = pause_font.render("PRESS P TO PAUSE", True, (255, 255, 100)) # Neon Yellow
        
        # Dimensions
        p_bg_w = pause_text.get_width() + 20
        p_bg_h = 30
        
        # Surface with high transparency
        p_surf = pygame.Surface((p_bg_w, p_bg_h), pygame.SRCALPHA)
        # Very transparent background (Alpha 60) to not hide food
        pygame.draw.rect(p_surf, (0, 0, 0, 60), (0, 0, p_bg_w, p_bg_h), border_radius=15)
        # Glowing Border
        pygame.draw.rect(p_surf, (255, 255, 100), (0, 0, p_bg_w, p_bg_h), width=1, border_radius=15)
        
        # Center text
        text_rect = pause_text.get_rect(center=(p_bg_w//2, p_bg_h//2))
        p_surf.blit(pause_text, text_rect)
        
        # Position
        self.screen.blit(p_surf, (SCREEN_WIDTH - p_bg_w - 10, SCREEN_HEIGHT - 40))

    def load_high_score(self):
        try:
            with open("high_score.txt", "r") as f:
                return int(f.read())
        except (FileNotFoundError, ValueError):
            return 0

    def save_high_score(self):
        with open("high_score.txt", "w") as f:
            f.write(str(self.high_score))

    def draw(self):
        self.draw_game_elements()
        pygame.display.flip()

    def show_game_over_screen(self):
        """Display game over screen with overlay, fade-in, and button boxes"""
        # Fade-in animation
        start_time = pygame.time.get_ticks()
        fade_complete = False
        
        while True:
            # Calculate fade progress
            elapsed = pygame.time.get_ticks() - start_time
            alpha = min(255, int((elapsed / FADE_DURATION) * 180))  # Max alpha 180 for overlay
            text_alpha = min(255, int((elapsed / FADE_DURATION) * 255))
            
            if elapsed >= FADE_DURATION:
                fade_complete = True
                alpha = 180
                text_alpha = 255
            
            # Redraw game state (WITHOUT FLIP)
            self.draw_game_elements()
            
            # Draw dark overlay
            overlay = create_fade_surface(SCREEN_WIDTH, SCREEN_HEIGHT, alpha)
            self.screen.blit(overlay, (0, 0))
            
            # Draw "GAME OVER" with red glow
            game_over_x = SCREEN_WIDTH // 2 - 150
            game_over_y = SCREEN_HEIGHT // 2 - 120
            draw_text_with_glow(self.screen, "GAME OVER", 64, 
                              (255, text_alpha // 255 * 255, text_alpha // 255 * 255), 
                              (100, 0, 0), game_over_x, game_over_y, glow_offset=3)
            
            # Draw final score
            score_font = pygame.font.Font(FONT_PATH, 40)
            score_text = f"Final Score: {self.score}"
            score_surf = score_font.render(score_text, True, (255, 255, 255, text_alpha))
            score_x = SCREEN_WIDTH // 2 - score_surf.get_width() // 2
            score_y = SCREEN_HEIGHT // 2 - 20
            self.screen.blit(score_surf, (score_x, score_y))
            
            # Draw button prompts with boxes
            button_y = SCREEN_HEIGHT // 2 + 60
            buttons = [
                ("R - Restart", pygame.K_r),
                ("M - Menu", pygame.K_m),
                ("Q - Quit", pygame.K_q)
            ]
            
            button_spacing = 70
            for i, (label, key) in enumerate(buttons):
                button_font = pygame.font.Font(FONT_PATH, 28)
                text_surf = button_font.render(label, True, (255, 255, 255, text_alpha))
                text_w, text_h = text_surf.get_size()
                
                # Calculate button position
                button_x = SCREEN_WIDTH // 2 - text_w // 2 - 10
                button_rect_y = button_y + i * button_spacing
                
                # Draw button background box
                padding = 10
                draw_rounded_rect(self.screen, (40, 40, 40), 
                                (button_x, button_rect_y, text_w + padding * 2, text_h + padding * 2),
                                radius=8, border_color=(100, 100, 100), border_width=2)
                
                # Draw text
                self.screen.blit(text_surf, (button_x + padding, button_rect_y + padding))
            
            pygame.display.flip()
            
            # Handle input (only after fade is complete)
            if fade_complete:
                for event in pygame.event.get():
                    if event.type == pygame.QUIT:
                        return "quit"
                    elif event.type == pygame.KEYDOWN:
                        if event.key == pygame.K_r:
                            self.reset()
                            return None
                        elif event.key == pygame.K_m:
                            return "menu"
                        elif event.key == pygame.K_q:
                            return "quit"
            else:
                # Clear event queue during animation
                pygame.event.clear()
            
            self.clock.tick(60)

    def wait_for_post_game_input(self):
        # Deprecated, logic moved to show_game_over_screen
        pass

    def run(self, fps):
        # Fade in transition at start
        for i in range(20):
            self.draw_game_elements()
            fade = create_fade_surface(SCREEN_WIDTH, SCREEN_HEIGHT, int(255 * (1 - i/20)))
            self.screen.blit(fade, (0,0))
            pygame.display.flip()
            pygame.time.delay(20)

        paused = False

        while self.running:
            self.clock.tick(fps)
            
            # Event Handling
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    return "quit"
                elif event.type == pygame.KEYDOWN:
                    if event.key == pygame.K_p:
                        paused = not paused
                    elif event.key == pygame.K_ESCAPE:
                         return "menu" # Quick exit to menu

            if paused:
                self.draw_game_elements()
                # Draw Pause Overlay
                overlay = create_fade_surface(SCREEN_WIDTH, SCREEN_HEIGHT, 100)
                self.screen.blit(overlay, (0,0))
                draw_centered_text(self.screen, "PAUSED", 64, WHITE, -20)
                draw_centered_text(self.screen, "Press P to Resume", 24, WHITE, 40)
                pygame.display.flip()
                continue

            self.handle_input()
            result = self.update()
            if result == "menu":
                return "menu"
            elif result == "quit":
                return "quit"
            elif result and result.startswith("game_over"):
                 return result # Handle game over if needed differently

            self.draw()
