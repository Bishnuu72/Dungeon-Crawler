import pygame
import constants

class Gem(pygame.sprite.Sprite):
    def __init__(self, pos):
        super().__init__()
        self.image = pygame.Surface((constants.GEM_SIZE, constants.GEM_SIZE), pygame.SRCALPHA)
        self.draw_gem()
        self.rect = self.image.get_rect(center=pos)

    def draw_gem(self):
        # Simple pixel-art gem (diamond shape)
        points = [
            (constants.GEM_SIZE // 2, 0),  # Top
            (constants.GEM_SIZE, constants.GEM_SIZE // 2),  # Right
            (constants.GEM_SIZE // 2, constants.GEM_SIZE),  # Bottom
            (0, constants.GEM_SIZE // 2)  # Left
        ]
        pygame.draw.polygon(self.image, constants.GEM_COLOR, points)
        pygame.draw.polygon(self.image, (200, 200, 0), points, 2)  # Outline