import pygame
import constants
import random
import math
from character import Character
from weapon import RangedWeapon
from enemy import Enemy, spawn_enemy
from gem import Gem  # For collectible gems

pygame.init()

screen = pygame.display.set_mode((constants.SCREEN_WIDTH, constants.SCREEN_HEIGHT))
pygame.display.set_caption("Dungeon Crawler")
clock = pygame.time.Clock()

# Fonts
FONT = pygame.font.Font(None, 32)  # For UI
BIG_FONT = pygame.font.Font(None, 60)  # For titles/messages
MENU_FONT = pygame.font.Font(None, 48)  # For menu buttons

# Global game state variables (declared here, but reset in run_game)
moving_left = False
moving_right = False
moving_up = False
moving_down = False
firing = False
game_over = False
player_hp = 0.0
kills = 0
kill_msg_until_ms = 0
current_round = 1
collected_gems = 0
total_gems = 0
mission_complete = False
mission_complete_time = 0
player = None
weapon = None
enemies = None
gems = None
next_spawn_ms = 0

# High score tracking (per session)
highest_kills = 0
highest_level = 0
restart_msg_until_ms = 0  # For "Round Restarted!" message

# Helper functions (defined at top level)
def draw_text(surface, text, pos, color=(240, 240, 240), center=False, font=FONT, shadow=True):
    t = font.render(text, True, color)
    r = t.get_rect()
    if center:
        r.center = pos
    else:
        r.topleft = pos
    if shadow:  # Add subtle shadow for beauty
        shadow_t = font.render(text, True, (20, 20, 20))
        surface.blit(shadow_t, (r.x + 2, r.y + 2))
    surface.blit(t, r)

def draw_bar(surface, x, y, w, h, frac, fg=(50, 205, 50), bg=(60, 60, 60), border=(20, 20, 20)):
    frac = max(0.0, min(1.0, frac))
    pygame.draw.rect(surface, bg, (x, y, w, h), border_radius=3)
    fill_w = int(w * frac)
    if fill_w > 0:
        pygame.draw.rect(surface, fg, (x, y, fill_w, h), border_radius=3)
    pygame.draw.rect(surface, border, (x, y, w, h), 2, border_radius=3)

def find_random_position(min_distance=0, avoid_pos=None):
    attempts = 100
    for _ in range(attempts):
        x = random.randint(0, constants.SCREEN_WIDTH - 1)
        y = random.randint(0, constants.SCREEN_HEIGHT - 1)
        if avoid_pos and math.dist((x, y), avoid_pos) < min_distance:
            continue
        return (x, y)
    return (constants.SCREEN_WIDTH // 2, constants.SCREEN_HEIGHT // 2)  # Fallback

def spawn_one_if_needed(now_ms):
    global next_spawn_ms
    if not game_over and not mission_complete and len(enemies) < current_round and now_ms >= next_spawn_ms:
        enemy_pos = find_random_position(min_distance=200, avoid_pos=player.pos)
        e = spawn_enemy(enemy_pos)
        enemies.add(e)
        next_spawn_ms = now_ms + 600  # spawn_delay_ms = 600

def reset_round(increment_round=False):
    global collected_gems, total_gems, mission_complete, current_round, next_spawn_ms, player_hp
    if increment_round:
        current_round += 1
    player.pos = pygame.math.Vector2(constants.SCREEN_WIDTH // 2, constants.SCREEN_HEIGHT // 2)
    player.rect.center = (constants.SCREEN_WIDTH // 2, constants.SCREEN_HEIGHT // 2)
    weapon.clear()
    enemies.empty()
    gems.empty()
    next_spawn_ms = 0
    collected_gems = 0
    total_gems = constants.BASE_GEMS_PER_ROUND + (current_round - 1) * 2  # Increase gems per round
    for _ in range(total_gems):
        pos = find_random_position(min_distance=50, avoid_pos=player.pos)
        gem = Gem(pos)
        gems.add(gem)
    mission_complete = False
    # Increase fire rate by 1 per round
    weapon.set_fire_rate(constants.FIRE_RATE + (current_round - 1))
    # Full health on reset
    player_hp = constants.PLAYER_HEALTH

def reset_game(restart_current_round=False):
    global current_round, player_hp, kills, kill_msg_until_ms, game_over, restart_msg_until_ms, highest_kills, highest_level
    # Update high scores
    highest_kills = max(highest_kills, kills)
    highest_level = max(highest_level, current_round)

    player_hp = float(constants.PLAYER_HEALTH)
    kills = 0
    kill_msg_until_ms = 0
    game_over = False
    if not restart_current_round:
        current_round = 1  # Full reset to round 1
    reset_round()  # Reset current round (or round 1)
    restart_msg_until_ms = pygame.time.get_ticks() + 1000  # Show restart message

# Main Menu Function (added high scores display)
def main_menu():
    button_width = 200
    button_height = 60
    play_button_rect = pygame.Rect((constants.SCREEN_WIDTH // 2 - button_width // 2, constants.SCREEN_HEIGHT // 2 - 50), (button_width, button_height))
    exit_button_rect = pygame.Rect((constants.SCREEN_WIDTH // 2 - button_width // 2, constants.SCREEN_HEIGHT // 2 + 50), (button_width, button_height))

    menu_run = True
    while menu_run:
        screen.fill(constants.BG)

        # Draw title
        draw_text(screen, "Dungeon Crawler", (constants.SCREEN_WIDTH // 2, constants.SCREEN_HEIGHT // 4), color=(255, 255, 255), center=True, font=BIG_FONT)

        # Draw high scores
        draw_text(screen, f"Highest Kills: {highest_kills} | Highest Level: {highest_level}", (constants.SCREEN_WIDTH // 2, constants.SCREEN_HEIGHT // 3), color=(200, 200, 200), center=True, font=FONT)

        # Draw buttons
        mouse_pos = pygame.mouse.get_pos()
        play_color = (100, 200, 100) if play_button_rect.collidepoint(mouse_pos) else (50, 150, 50)
        exit_color = (200, 100, 100) if exit_button_rect.collidepoint(mouse_pos) else (150, 50, 50)
        
        pygame.draw.rect(screen, play_color, play_button_rect, border_radius=10)
        draw_text(screen, "Play", play_button_rect.center, color=(255, 255, 255), center=True, font=MENU_FONT, shadow=False)
        
        pygame.draw.rect(screen, exit_color, exit_button_rect, border_radius=10)
        draw_text(screen, "Exit", exit_button_rect.center, color=(255, 255, 255), center=True, font=MENU_FONT, shadow=False)

        # Event handling for menu
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                return False  # Quit the game
            elif event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
                if play_button_rect.collidepoint(event.pos):
                    return True  # Start the game
                if exit_button_rect.collidepoint(event.pos):
                    return False  # Quit the game

        pygame.display.update()
        clock.tick(30)  # Lower FPS for menu to save CPU

# Game Function (the original game loop)
def run_game():
    global moving_left, moving_right, moving_up, moving_down, firing, game_over, player_hp, kills, kill_msg_until_ms
    global current_round, collected_gems, total_gems, mission_complete, mission_complete_time, player, weapon, enemies, gems, next_spawn_ms, restart_msg_until_ms

    # Reset variables
    moving_left = False
    moving_right = False
    moving_up = False
    moving_down = False
    firing = False
    game_over = False
    player_hp = float(constants.PLAYER_HEALTH)
    kills = 0
    kill_msg_until_ms = 0
    current_round = 1
    collected_gems = 0
    total_gems = 0
    mission_complete = False
    mission_complete_time = 0
    next_spawn_ms = 0
    restart_msg_until_ms = 0

    # Initialize game objects
    player = Character(constants.SCREEN_WIDTH // 2, constants.SCREEN_HEIGHT // 2)
    weapon = RangedWeapon(player, fire_rate=constants.FIRE_RATE, bullet_speed=constants.BULLET_SPEED, damage=constants.BULLET_DAMAGE)
    enemies = pygame.sprite.Group()
    gems = pygame.sprite.Group()

    # Initialize for round 1
    reset_round()

    # Main game loop
    run = True
    while run:
        dt = clock.tick(constants.FPS) / 1000.0
        now = pygame.time.get_ticks()

        # Spawn enemy if needed
        spawn_one_if_needed(now)

        # Clear screen with plain BG
        screen.fill(constants.BG)

        # Handle player movement
        dx = (int(moving_right) - int(moving_left)) * constants.SPEED * dt
        dy = (int(moving_down) - int(moving_up)) * constants.SPEED * dt
        if game_over or mission_complete:
            dx = dy = 0
        player.move(dx, dy)

        # Handle firing (hold to auto-fire)
        if firing and not game_over and not mission_complete:
            weapon.shoot(target_pos=pygame.mouse.get_pos())

        # Update enemies (multiple now possible)
        for enemy in enemies:
            if enemy.alive() and not game_over and not mission_complete:
                # Adjust speed based on round (e.g., +10% per round)
                enemy.speed = constants.ENEMY_SPEED * (1 + 0.1 * (current_round - 1))
                enemy.update(dt, target_pos=player.pos)
                if enemy.rect.colliderect(player.rect):
                    player_hp -= enemy.contact_dps * dt
                    if player_hp <= 0 and not game_over:
                        player_hp = 0
                        game_over = True
                        firing = False

        # Update bullets and collisions
        if not game_over and not mission_complete:
            weapon.update(dt, screen_rect=screen.get_rect(), enemies=enemies)

        # Check for enemy death (clean up dead enemies)
        for enemy in list(enemies):
            if not enemy.alive():
                kills += 1
                kill_msg_until_ms = now + 1000
                enemy.kill()  # Remove from group

        # Check gem collection
        if not game_over and not mission_complete:
            collected = pygame.sprite.spritecollide(player, gems, True)  # True: kill (remove) on collision
            collected_gems += len(collected)
            if collected_gems >= total_gems:
                mission_complete = True
                mission_complete_time = now

        # Check for mission complete delay and start next round
        if mission_complete and now - mission_complete_time >= constants.MISSION_COMPLETE_DELAY_MS:
            reset_round(increment_round=True)

        # Drawing (only essentials)
        gems.draw(screen)  # Draw gems
        enemies.draw(screen)
        for e in enemies:  # Enemy health bars
            frac = e.health / e.max_health
            bar_w = max(40, e.size)
            draw_bar(screen, e.rect.centerx - bar_w // 2, e.rect.top - 12, bar_w, 6, frac, fg=(220, 60, 60))
        player.draw(screen)
        weapon.draw(screen)

        # UI (enhanced with shadows)
        draw_text(screen, f"Round: {current_round}", (constants.SCREEN_WIDTH // 2 - 100, 8), center=False, font=FONT)
        draw_text(screen, f"Kills: {kills}", (constants.SCREEN_WIDTH // 2, 8), center=True, font=FONT)
        draw_text(screen, f"Enemies: {len(enemies)}/{current_round}", (constants.SCREEN_WIDTH // 2 + 150, 8), center=False, font=FONT)
        BAR_W, BAR_H = 180, 16
        draw_text(screen, "HP", (12, 10), font=FONT)
        draw_bar(screen, 48, 12, BAR_W, BAR_H, player_hp / constants.PLAYER_HEALTH, fg=(80, 200, 120))
        draw_text(screen, f"{int(player_hp)}/{constants.PLAYER_HEALTH}", (48 + BAR_W + 8, 10), font=FONT)
        draw_text(screen, f"Gems: {collected_gems}/{total_gems}", (12, 40), font=FONT)
        if now < kill_msg_until_ms:
            draw_text(screen, "Enemy Killed!", (constants.SCREEN_WIDTH // 2, 40), color=(255, 230, 120), center=True, font=FONT)
        if mission_complete:
            draw_text(screen, "Mission Completed!", (constants.SCREEN_WIDTH // 2, constants.SCREEN_HEIGHT // 2), color=(120, 255, 120), center=True, font=BIG_FONT)
        if now < restart_msg_until_ms:
            draw_text(screen, "Round Restarted!", (constants.SCREEN_WIDTH // 2, 60), color=(120, 255, 120), center=True, font=FONT)
        draw_text(screen, constants.VERSION, (constants.SCREEN_WIDTH - 60, constants.SCREEN_HEIGHT - 24), color=(100, 100, 100), font=FONT)

        # Game over overlay
        if game_over:
            overlay = pygame.Surface((constants.SCREEN_WIDTH, constants.SCREEN_HEIGHT), pygame.SRCALPHA)
            overlay.fill((0, 0, 0, 150))
            screen.blit(overlay, (0, 0))
            draw_text(screen, "GAME OVER", (constants.SCREEN_WIDTH // 2, constants.SCREEN_HEIGHT // 2 - 20), color=(255, 80, 80), center=True, font=BIG_FONT)
            draw_text(screen, "Press R to restart current round or ESC to quit", (constants.SCREEN_WIDTH // 2, constants.SCREEN_HEIGHT // 2 + 24), color=(230, 230, 230), center=True, font=FONT)

        # Event handling
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                run = False
            elif event.type == pygame.KEYDOWN:
                if event.key in (pygame.K_a, pygame.K_LEFT): moving_left = True
                if event.key in (pygame.K_d, pygame.K_RIGHT): moving_right = True
                if event.key in (pygame.K_w, pygame.K_UP): moving_up = True
                if event.key in (pygame.K_s, pygame.K_DOWN): moving_down = True
                if event.key == pygame.K_SPACE and not game_over:
                    firing = True
                if event.key == pygame.K_r and game_over:
                    reset_game(restart_current_round=True)  # Restart current round
                if event.key == pygame.K_ESCAPE and game_over:
                    run = False
            elif event.type == pygame.KEYUP:
                if event.key in (pygame.K_a, pygame.K_LEFT): moving_left = False
                if event.key in (pygame.K_d, pygame.K_RIGHT): moving_right = False
                if event.key in (pygame.K_w, pygame.K_UP): moving_up = False
                if event.key in (pygame.K_s, pygame.K_DOWN): moving_down = False
                if event.key == pygame.K_SPACE: firing = False
            elif event.type == pygame.MOUSEBUTTONDOWN and event.button == 1 and not game_over:
                firing = True
            elif event.type == pygame.MOUSEBUTTONUP and event.button == 1:
                firing = False

        pygame.display.update()

# Run the menu first
if main_menu():
    run_game()  # Start the game if "Play" is clicked

pygame.quit()