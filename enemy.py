import random
import pygame
import constants

# Defaults (you can override in constants.py if you want)
ENEMY_SPEED = getattr(constants, "ENEMY_SPEED", 140)
ENEMY_HEALTH = getattr(constants, "ENEMY_HEALTH", 70)
ENEMY_CONTACT_DPS = getattr(constants, "ENEMY_CONTACT_DPS", 15)

MONSTER_BODY = (80, 170, 95)
MONSTER_BELLY = (120, 210, 150)
MONSTER_OUTLINE = (30, 60, 40)
HORN = (220, 220, 220)
EYE_WHITE = (250, 250, 250)
EYE_PUPIL = (20, 20, 20)
MOUTH = (180, 50, 50)

class Enemy(pygame.sprite.Sprite):
    def __init__(self, pos, size=40, speed=ENEMY_SPEED, health=ENEMY_HEALTH, contact_dps=ENEMY_CONTACT_DPS):
        super().__init__()
        self.size = size
        self.speed = speed
        self.max_health = max(1, int(health))
        self.health = float(self.max_health)
        self.contact_dps = float(contact_dps)

        w = h = size
        self.image = pygame.Surface((w, h), pygame.SRCALPHA)
        self._draw_monster(self.image, w, h)
        self.rect = self.image.get_rect(center=pos)

        self.pos = pygame.math.Vector2(self.rect.center)

    def _draw_monster(self, surf, w, h):
        cx, cy = w // 2, h // 2
        r = min(w, h) // 2 - 1

        # body
        pygame.draw.ellipse(surf, MONSTER_BODY, (w*0.1, h*0.15, w*0.8, h*0.75))
        pygame.draw.ellipse(surf, MONSTER_OUTLINE, (w*0.1, h*0.15, w*0.8, h*0.75), 2)

        # belly
        pygame.draw.ellipse(surf, MONSTER_BELLY, (w*0.28, h*0.45, w*0.44, h*0.35))

        # horns
        horn_left = [(w*0.28, h*0.12), (w*0.10, h*0.00), (w*0.18, h*0.20)]
        horn_right = [(w*0.72, h*0.12), (w*0.90, h*0.00), (w*0.82, h*0.20)]
        pygame.draw.polygon(surf, HORN, horn_left)
        pygame.draw.polygon(surf, HORN, horn_right)
        pygame.draw.polygon(surf, MONSTER_OUTLINE, horn_left, 2)
        pygame.draw.polygon(surf, MONSTER_OUTLINE, horn_right, 2)

        # eyes
        eye_dx, eye_y = int(w*0.14), int(h*0.38)
        pygame.draw.circle(surf, EYE_WHITE, (cx - eye_dx, eye_y), int(w*0.07))
        pygame.draw.circle(surf, EYE_WHITE, (cx + eye_dx, eye_y), int(w*0.07))
        pygame.draw.circle(surf, EYE_PUPIL, (cx - eye_dx, eye_y), int(w*0.03))
        pygame.draw.circle(surf, EYE_PUPIL, (cx + eye_dx, eye_y), int(w*0.03))

        # mouth
        mouth_rect = pygame.Rect(0, 0, int(w*0.3), int(h*0.12))
        mouth_rect.center = (cx, int(h*0.62))
        pygame.draw.rect(surf, MOUTH, mouth_rect, border_radius=6)
        pygame.draw.rect(surf, MONSTER_OUTLINE, mouth_rect, 2, border_radius=6)

    def take_damage(self, amount):
        self.health -= amount
        if self.health <= 0:
            self.kill()

    def update(self, dt, target_pos=None):
        if target_pos is not None:
            direction = pygame.math.Vector2(target_pos) - self.pos
            if direction.length_squared() > 0:
                direction.normalize_ip()
                self.pos += direction * self.speed * dt

        # Clamp to screen (no walls)
        half = self.size / 2
        self.pos.x = max(half, min(constants.SCREEN_WIDTH - half, self.pos.x))
        self.pos.y = max(half, min(constants.SCREEN_HEIGHT - half, self.pos.y))
        self.rect.center = (round(self.pos.x), round(self.pos.y))


def spawn_enemy(pos):
    """
    Create one monster at the given position.
    """
    size = random.choice([38, 42, 46])
    speed = ENEMY_SPEED + random.randint(-20, 25)
    health = ENEMY_HEALTH + random.randint(-10, 20)
    dps = ENEMY_CONTACT_DPS + random.randint(-3, 5)
    return Enemy(pos, size=size, speed=speed, health=health, contact_dps=dps)