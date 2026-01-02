# utils.py

import pygame
from settings import FONT_PATH, WHITE

def draw_centered_text(surface, text, size, color=WHITE, y_offset=0):
    font = pygame.font.Font(FONT_PATH, size)
    label = font.render(text, True, color)
    surface.blit(
        label,
        (
            (surface.get_width() - label.get_width()) // 2,
            (surface.get_height() - label.get_height()) // 2 + y_offset
        )
    )

def draw_text_with_glow(surface, text, size, color, glow_color, x, y, glow_offset=2):
    """Draw text with a glow/shadow effect"""
    font = pygame.font.Font(FONT_PATH, size)
    # Draw glow (offset in multiple directions)
    glow_label = font.render(text, True, glow_color)
    for dx, dy in [(-glow_offset, -glow_offset), (glow_offset, -glow_offset), 
                   (-glow_offset, glow_offset), (glow_offset, glow_offset)]:
        surface.blit(glow_label, (x + dx, y + dy))
    # Draw main text
    label = font.render(text, True, color)
    surface.blit(label, (x, y))
    return label.get_width(), label.get_height()

def draw_rounded_rect(surface, color, rect, radius=10, border_color=None, border_width=0):
    """Draw a rounded rectangle"""
    x, y, w, h = rect
    # Draw rounded rectangle using circles and rects
    pygame.draw.rect(surface, color, (x + radius, y, w - 2 * radius, h))
    pygame.draw.rect(surface, color, (x, y + radius, w, h - 2 * radius))
    pygame.draw.circle(surface, color, (x + radius, y + radius), radius)
    pygame.draw.circle(surface, color, (x + w - radius, y + radius), radius)
    pygame.draw.circle(surface, color, (x + radius, y + h - radius), radius)
    pygame.draw.circle(surface, color, (x + w - radius, y + h - radius), radius)
    
    # Draw border if specified
    if border_color and border_width > 0:
        pygame.draw.rect(surface, border_color, (x + radius, y, w - 2 * radius, border_width))
        pygame.draw.rect(surface, border_color, (x + radius, y + h - border_width, w - 2 * radius, border_width))
        pygame.draw.rect(surface, border_color, (x, y + radius, border_width, h - 2 * radius))
        pygame.draw.rect(surface, border_color, (x + w - border_width, y + radius, border_width, h - 2 * radius))

def create_fade_surface(width, height, alpha):
    """Create a semi-transparent overlay surface"""
    surface = pygame.Surface((width, height))
    surface.set_alpha(alpha)
    surface.fill((0, 0, 0))
    return surface

