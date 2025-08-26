import pygame
import math
import constants

class Character:
    def __init__(self, x, y, w=40, h=64):
        self.rect = pygame.Rect(0, 0, w, h)
        self.rect.center = (x, y)
        self.pos = pygame.math.Vector2(self.rect.center)

    def move(self, dx, dy):
        # Normalize diagonal speed
        if dx != 0 and dy != 0:
            scale = math.sqrt(2) / 2
            dx *= scale
            dy *= scale

        # Update position (free movement, clamp to screen only)
        self.pos.x += dx
        self.pos.y += dy

        # Clamp to screen bounds
        half_w = self.rect.width / 2
        half_h = self.rect.height / 2
        self.pos.x = max(half_w, min(constants.SCREEN_WIDTH - half_w, self.pos.x))
        self.pos.y = max(half_h, min(constants.SCREEN_HEIGHT - half_h, self.pos.y))
        self.rect.center = (round(self.pos.x), round(self.pos.y))

    def draw(self, surface):
        # simple "person" made of shapes inside self.rect
        x, y = self.rect.topleft
        w, h = self.rect.size

        SKIN = (230, 200, 170)
        SHIRT = (70, 130, 230)
        PANTS = (55, 65, 95)
        OUTLINE = (30, 30, 30)

        # head
        head_r = int(h * 0.18)
        head_cx = x + w // 2
        head_cy = y + head_r + 2
        pygame.draw.circle(surface, SKIN, (head_cx, head_cy), head_r)
        pygame.draw.circle(surface, OUTLINE, (head_cx, head_cy), head_r, 2)

        # torso
        torso_w = int(w * 0.42)
        torso_h = int(h * 0.35)
        torso_x = x + (w - torso_w) // 2
        torso_y = head_cy + head_r // 2
        torso_rect = pygame.Rect(torso_x, torso_y, torso_w, torso_h)
        pygame.draw.rect(surface, SHIRT, torso_rect, border_radius=6)
        pygame.draw.rect(surface, OUTLINE, torso_rect, 2, border_radius=6)

        # arms
        shoulder_y = torso_y + int(torso_h * 0.18)
        arm_span = int(w * 0.48)
        left_shoulder = (x + (w - arm_span) // 2, shoulder_y)
        right_shoulder = (x + (w + arm_span) // 2, shoulder_y)
        left_hand = (left_shoulder[0] - int(w * 0.08), shoulder_y + int(h * 0.18))
        right_hand = (right_shoulder[0] + int(w * 0.08), shoulder_y + int(h * 0.18))
        pygame.draw.line(surface, SHIRT, left_shoulder, left_hand, 6)
        pygame.draw.line(surface, SHIRT, right_shoulder, right_hand, 6)
        pygame.draw.line(surface, OUTLINE, left_shoulder, left_hand, 2)
        pygame.draw.line(surface, OUTLINE, right_shoulder, right_hand, 2)

        # legs
        waist_y = torso_y + torso_h
        hip_left = (head_cx - int(torso_w * 0.25), waist_y)
        hip_right = (head_cx + int(torso_w * 0.25), waist_y)
        foot_left = (x + int(w * 0.35), y + h - 2)
        foot_right = (x + int(w * 0.65), y + h - 2)
        pygame.draw.line(surface, PANTS, hip_left, foot_left, 7)
        pygame.draw.line(surface, PANTS, hip_right, foot_right, 7)
        pygame.draw.line(surface, OUTLINE, hip_left, foot_left, 2)
        pygame.draw.line(surface, OUTLINE, hip_right, foot_right, 2)

        # eyes (tiny dots)
        eye_y = head_cy - int(head_r * 0.2)
        eye_dx = int(head_r * 0.5)
        pygame.draw.circle(surface, OUTLINE, (head_cx - eye_dx, eye_y), 2)
        pygame.draw.circle(surface, OUTLINE, (head_cx + eye_dx, eye_y), 2)