import math
import random
import pygame
import constants

# Safe defaults if some constants aren't defined in your constants.py
SCREEN_W = getattr(constants, "SCREEN_WIDTH", 800)
SCREEN_H = getattr(constants, "SCREEN_HEIGHT", 600)
BULLET_SPEED = getattr(constants, "BULLET_SPEED", 500)          # pixels per second
BULLET_DAMAGE = getattr(constants, "BULLET_DAMAGE", 25)
BULLET_LENGTH = 12  # Length of streak (enhanced for beauty)
BULLET_WIDTH = 3
BULLET_COLOR = (255, 230, 120)  # Yellow (no blue)
BULLET_LIFETIME_MS = getattr(constants, "BULLET_LIFETIME_MS", 2000)
FIRE_RATE = getattr(constants, "FIRE_RATE", 6)                  # shots per second
BULLET_SPREAD_DEG = getattr(constants, "BULLET_SPREAD_DEG", 2)  # small random angle

class Projectile(pygame.sprite.Sprite):
    def __init__(self, pos, direction, speed=BULLET_SPEED, damage=BULLET_DAMAGE,
                 length=BULLET_LENGTH, width=BULLET_WIDTH, color=BULLET_COLOR, lifetime_ms=BULLET_LIFETIME_MS):
        super().__init__()
        self.pos = pygame.math.Vector2(pos)
        self.vel = pygame.math.Vector2(direction)
        self.angle = math.degrees(math.atan2(self.vel.y, self.vel.x))  # For rotating the streak
        if self.vel.length_squared() == 0:
            self.vel = pygame.math.Vector2(1, 0)
        else:
            self.vel = self.vel.normalize() * speed

        self.damage = damage
        self.spawn_time = pygame.time.get_ticks()
        self.lifetime_ms = lifetime_ms

        # Draw a streak (line) instead of circle for beauty and to avoid "big circle" issue
        self.image = pygame.Surface((length, width), pygame.SRCALPHA)
        pygame.draw.rect(self.image, color, (0, 0, length, width))
        self.image = pygame.transform.rotate(self.image, -self.angle)  # Rotate to direction
        self.rect = self.image.get_rect(center=(round(self.pos.x), round(self.pos.y)))

    def update(self, dt, screen_rect):
        # dt in seconds
        self.pos += self.vel * dt
        self.rect.center = (int(self.pos.x), int(self.pos.y))

        # despawn if off-screen or expired
        if not screen_rect.colliderect(self.rect):
            self.kill()
            return
        if pygame.time.get_ticks() - self.spawn_time > self.lifetime_ms:
            self.kill()
            return


class RangedWeapon:
    """
    Simple ranged weapon:
    - attach to a player (owner) with a rect.center
    - call shoot(target_pos=mouse_pos) to fire
    - call update(dt, screen_rect, enemies_group) every frame
    - call draw(surface) to render bullets
    """
    def __init__(self, owner, fire_rate=FIRE_RATE, bullet_speed=BULLET_SPEED,
                 damage=BULLET_DAMAGE, spread_deg=BULLET_SPREAD_DEG):
        self.owner = owner
        self.bullet_speed = bullet_speed
        self.damage = damage
        self.spread_deg = spread_deg
        self.projectiles = pygame.sprite.Group()

        self.fire_rate = fire_rate  # Store fire rate
        self.cooldown_ms = max(1, int(1000 / max(0.001, fire_rate)))
        self._last_shot_ms = -10_000

        # stats (optional)
        self.shots_fired = 0
        self.shots_hit = 0

    def set_fire_rate(self, new_rate):
        """Dynamically update the fire rate and recalculate cooldown."""
        self.fire_rate = max(1, new_rate)  # Ensure at least 1 to avoid division by zero
        self.cooldown_ms = max(1, int(1000 / max(0.001, self.fire_rate)))

    def _now(self):
        return pygame.time.get_ticks()

    def can_shoot(self):
        return (self._now() - self._last_shot_ms) >= self.cooldown_ms

    def shoot(self, target_pos=None, direction=None):
        """
        Fire one bullet.
        - target_pos: (x,y) on screen (e.g., mouse position)
        - direction: normalized vector (if you prefer keyboard-aimed shooting)
        """
        if not self.can_shoot():
            return False

        origin = pygame.math.Vector2(self.owner.rect.center)

        if direction is None:
            if target_pos is None:
                # default forward if nothing provided
                direction = pygame.math.Vector2(1, 0)
            else:
                direction = pygame.math.Vector2(target_pos) - origin

        if direction.length_squared() == 0:
            direction = pygame.math.Vector2(1, 0)

        # apply small random spread
        if self.spread_deg > 0:
            angle = math.radians(random.uniform(-self.spread_deg, self.spread_deg))
            direction = direction.rotate_rad(angle)

        bullet = Projectile(
            pos=origin,
            direction=direction,
            speed=self.bullet_speed,
            damage=self.damage
        )
        self.projectiles.add(bullet)

        self._last_shot_ms = self._now()
        self.shots_fired += 1
        return True

    def update(self, dt, screen_rect=None, enemies=None):
        """
        dt: seconds per frame (clock.tick(FPS)/1000)
        screen_rect: screen.get_rect()
        enemies: pygame.sprite.Group (or iterable) of enemy Sprites with .rect,
                 optionally with .take_damage(amount) or .health attribute.
        Returns: list of enemies hit this frame.
        """
        if screen_rect is None:
            screen_rect = pygame.Rect(0, 0, SCREEN_W, SCREEN_H)

        # move bullets and cull
        for p in list(self.projectiles):
            p.update(dt, screen_rect)

        hits_this_frame = []

        if enemies:
            if not isinstance(enemies, pygame.sprite.Group):
                enemies = pygame.sprite.Group(enemies)

            collisions = pygame.sprite.groupcollide(self.projectiles, enemies, dokilla=True, dokillb=False)
            for _bullet, hit_list in collisions.items():
                for enemy in hit_list:
                    # apply damage if enemy supports it
                    if hasattr(enemy, "take_damage") and callable(enemy.take_damage):
                        enemy.take_damage(self.damage)
                    elif hasattr(enemy, "health"):
                        enemy.health -= self.damage
                        if enemy.health <= 0 and hasattr(enemy, "kill"):
                            enemy.kill()
                    hits_this_frame.append(enemy)
                    self.shots_hit += 1

        return hits_this_frame

    def draw(self, surface):
        self.projectiles.draw(surface)

    def clear(self):
        for p in list(self.projectiles):
            p.kill()