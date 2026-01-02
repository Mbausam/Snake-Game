# main.py (updated)

import pygame
from game import Game
from menu import Menu

def main():
    pygame.init()
    screen = pygame.display.set_mode((600, 600))
    pygame.display.set_caption("Snake Game")

    menu = Menu()

    running = True
    while running:
        choice = None
        while choice is None:
            menu.draw(screen)
            choice = menu.handle_input()

        if choice == "start":
            settings = menu.get_settings()
            game = Game()
            game.use_obstacles = settings["obstacles"]
            game.difficulty = settings["difficulty"]
            game.set_audio_settings(settings["music_on"], settings["sound_on"])
            game.reset()  # Ensure obstacles are generated based on setting
            result = game.run(settings["fps"])  # Now passing just the fps value
            if result == "quit":
                running = False
        elif choice == "quit":
            running = False

    pygame.quit()

if __name__ == "__main__":
    main()