import asyncio
import platform
import pygame
import random
import sys
import math
from helpers import GameState, GameRenderer, AudioManager, draw_button

# Initialize Pygame and mixer
pygame.init()
pygame.mixer.init()

# Sounds moved to AudioManager
# Refs to GameState
class MatchState:
    def __init__(self):
        self.player = None
        self.opponent = None
        self.ball = None
        self.player_score = 0
        self.opponent_score = 0
        self.particle_system = None


# Constants
WIDTH, HEIGHT = 800, 600
FPS = 60
WINNING_SCORE = 5

# Colors
BG_COLOR_1 = (10, 10, 30)
BG_COLOR_2 = (25, 10, 40)
CYAN = (0, 255, 255)
PURPLE = (200, 50, 255)
WHITE = (255, 255, 255)
YELLOW = (255, 255, 0)
RED = (255, 50, 50)
ORANGE = (255, 165, 0)
GREEN = (50, 255, 50)
GOLD = (255, 215, 0)
BLUE = (50, 100, 255)
NEON_BLUE = (0, 150, 255)

# Pygame setup
screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("PONG 🏓")
clock = pygame.time.Clock()
# Fonts
try:
    font = pygame.font.Font(None, 60)
    small_font = pygame.font.Font(None, 30)
    tiny_font = pygame.font.Font(None, 20)
    alert_font = pygame.font.Font(None, 80)
except:
    pass # fallback or exit

# Initialize Subsystems
renderer = GameRenderer(WIDTH, HEIGHT, [BG_COLOR_1, BG_COLOR_2])
audio_manager = AudioManager()
audio_manager.load_sound("hit", "hit.wav")
audio_manager.load_sound("wall", "wall.wav")
audio_manager.load_sound("score", "score.wav")

# ---------------- ASSET LOADING ----------------
assets = {
    "paddle": {},
    "ball": {}
}

def load_image_with_fallback(name, w, h, fallback_color=None):
    try:
        img = pygame.image.load(name)
        return pygame.transform.scale(img, (w, h))
    except (pygame.error, FileNotFoundError):
        if fallback_color:
            surf = pygame.Surface((w, h))
            surf.fill(fallback_color)
            return surf
        return None

def create_default_paddle(width, height, color):
    surf = pygame.Surface((width, height))
    surf.fill(color)
    return surf

def create_default_ball(size, color):
    surf = pygame.Surface((size, size), pygame.SRCALPHA)
    pygame.draw.circle(surf, color, (size//2, size//2), size//2)
    return surf

def load_image(name, w, h): # Backwards compatibility wrapper if needed, or just replace usages
    return load_image_with_fallback(name, w, h)

# Load Skins
# Load Skins
assets["paddle"]["Classic"] = (load_image_with_fallback("paddle_left.png", 15, 100, CYAN), load_image_with_fallback("paddle_right.png", 15, 100, PURPLE))
assets["paddle"]["Inferno"] = (load_image_with_fallback("paddle_inferno.png", 15, 100, ORANGE), load_image_with_fallback("paddle_inferno.png", 15, 100, RED))
assets["paddle"]["Glitch"] = (load_image_with_fallback("paddle_glitch.png", 15, 100, GREEN), load_image_with_fallback("paddle_glitch.png", 15, 100, GREEN))

# Load Preview Skins (Larger, correct aspect ratio for menu)
assets["preview_paddle"] = {}
assets["preview_paddle"]["Classic"] = load_image_with_fallback("paddle_left.png", 50, 130, CYAN)
assets["preview_paddle"]["Inferno"] = load_image_with_fallback("paddle_inferno.png", 50, 130, ORANGE)
# Deleted Duplicate Classic line
assets["preview_paddle"]["Glitch"] = load_image_with_fallback("paddle_glitch.png", 50, 130, GREEN)

# Load Ball Skins
assets["ball"]["Classic"] = load_image_with_fallback("ball.png", 20, 20, WHITE)
assets["ball"]["Gold"] = load_image_with_fallback("ball_gold.png", 20, 20, GOLD)
assets["ball"]["Energy"] = load_image_with_fallback("ball_energy.png", 20, 20, BLUE)

# Load Preview Balls (Larger, clearer for menu)
assets["preview_ball"] = {}
assets["preview_ball"]["Classic"] = load_image_with_fallback("ball.png", 60, 60, WHITE)
assets["preview_ball"]["Gold"] = load_image_with_fallback("ball_gold.png", 60, 60, GOLD)
assets["preview_ball"]["Energy"] = load_image_with_fallback("ball_energy.png", 60, 60, BLUE)

images_loaded = True

# ---------------- GLOBAL SETTINGS ----------------
PADDLE_SKINS = ["Classic", "Inferno", "Glitch"]
BALL_SKINS = ["Classic", "Gold", "Energy"]
current_paddle_skin = 0
current_ball_skin = 0

# Skin Properties (Colors for glow/particles)
SKIN_COLORS = {
    "Classic": (CYAN, PURPLE),
    "Inferno": (ORANGE, RED),
    "Glitch": (GREEN, GREEN)
}

BALL_COLORS = {
    "Classic": WHITE,
    "Gold": GOLD,
    "Energy": BLUE
}

class Particle:
    def __init__(self, x, y, color, velocity_x, velocity_y):
        self.x = x
        self.y = y
        self.color = color
        self.vx = velocity_x
        self.vy = velocity_y
        self.lifetime = 30
        self.age = 0
        self.size = random.randint(2, 5)

    def update(self):
        self.x += self.vx
        self.y += self.vy
        self.vy += 0.2
        self.age += 1
        return self.age < self.lifetime

    def draw(self):
        alpha = int(255 * (1 - self.age / self.lifetime))
        size = int(self.size * (1 - self.age / self.lifetime))
        if size > 0:
            s = pygame.Surface((size * 2, size * 2), pygame.SRCALPHA)
            pygame.draw.circle(s, (*self.color, alpha), (size, size), size)
            screen.blit(s, (int(self.x) - size, int(self.y) - size))


class ParticleSystem:
    def __init__(self):
        self.particles = []

    def emit(self, x, y, color, count=10):
        for _ in range(count):
            angle = random.uniform(0, 2 * math.pi)
            speed = random.uniform(2, 6)
            vx = math.cos(angle) * speed
            vy = math.sin(angle) * speed
            self.particles.append(Particle(x, y, color, vx, vy))

    def update(self):
        self.particles = [p for p in self.particles if p.update()]

    def draw(self):
        for p in self.particles:
            p.draw()


class FloatingText:
    def __init__(self, text, x, y, color, size=40):
        self.text = text
        self.x = x
        self.y = y
        self.color = color
        self.lifetime = 60
        self.age = 0
        self.font = pygame.font.Font(None, size)
    
    def update(self):
        self.y -= 1
        self.age += 1
        return self.age < self.lifetime
        
    def draw(self):
        alpha = int(255 * (1 - self.age / self.lifetime))
        text_surf = self.font.render(self.text, True, self.color)
        alpha_surf = pygame.Surface(text_surf.get_size(), pygame.SRCALPHA)
        alpha_surf.fill((255, 255, 255, alpha))
        text_surf.set_alpha(alpha)
        screen.blit(text_surf, (self.x - text_surf.get_width() // 2, self.y))


class Paddle:
    def __init__(self, x, is_ai=False, difficulty="Medium", is_left=True):
        self.rect = pygame.Rect(x, HEIGHT // 2 - 50, 15, 100)
        self.base_speed = 10  # Increased from 7 for faster movement
        self.difficulty = difficulty
        self.is_ai = is_ai
        self.is_left = is_left
        self.reaction_timer = 0
        self.prediction_timer = 0
        self.target_y = None
        self.max_speed = 0
        self.smoothing_factor = 0
        self.error_margin = 0
        self.prediction_interval = 0
        self.hesitation_chance = 0
        self.update_speed()

    def update_speed(self):
        # Base stats - Tuned for better progression
        if self.difficulty == "Easy":
            # Buffed Easy: Not a toy anymore, but still forgiving.
            self.speed = self.base_speed * 0.55  # Was 0.5
            self.max_speed = 6                   # Was 5
            self.smoothing_factor = 0.1
            self.error_margin = 100              # Was 120
            self.prediction_interval = 25        # Was 30
            self.hesitation_chance = 0.3         # Was 0.35
        elif self.difficulty == "Medium":
            # Re-Nerfed Medium: Starts remarkably easier to fix "unbeatable" complaint
            self.speed = self.base_speed * 0.7   # Was 0.75
            self.max_speed = 7.5                 # Was 8
            self.smoothing_factor = 0.12
            self.error_margin = 80               # High error margin to ensure misses
            self.prediction_interval = 15        # Slower updates
            self.hesitation_chance = 0.2         # High hesitation (20% chance to skip move)
        else:
            self.speed = self.base_speed * 1.2
            self.max_speed = 15
            self.smoothing_factor = 0.25
            self.error_margin = 0
            self.prediction_interval = 1
            self.hesitation_chance = 0.0

        # Save initial values for adaptive restore
        self.initial_speed = self.speed
        self.initial_error = self.error_margin
        self.initial_hesitation = self.hesitation_chance

    def move(self, up, down, match_state=None):
        if not self.is_ai:
            if up and self.rect.top > 0:
                self.rect.y -= self.base_speed
            if down and self.rect.bottom < HEIGHT:
                self.rect.y += self.base_speed
        else:
            if match_state:
                self.auto_move(match_state)

    def auto_move(self, match_state):
        # global ball, player_score, opponent_score (REMOVED)
        ball = match_state.ball
        player_score = match_state.player_score
        opponent_score = match_state.opponent_score
        
        # --- Adaptive Difficulty (Rubber Banding) ---
        my_score = opponent_score if not self.is_left else player_score
        enemy_score = player_score if not self.is_left else opponent_score
        
        score_diff = enemy_score - my_score # Positive = Player Leading, Negative = AI Leading
        
        if self.difficulty in ["Easy", "Medium"]:
            # Clamp diff to reasonable range (-2 to +4)
            diff = max(-2, min(score_diff, 4)) 
            
            # Tuning multipliers
            # speed_mult = 0.08  (REMOVED: scaling max_speed instead)
            error_mod = 12     # 12px accuracy change per point
            hes_mod = 0.02     # 2% hesitation change per point
            
            # Apply buffs/nerfs
            # Scale Max Speed instead of Base Speed
            speed_buff = 1 + (diff * 0.1) # 10% per point
            self.max_speed = 7.5 * speed_buff if self.difficulty == "Medium" else 6 * speed_buff

            self.error_margin = max(10, self.initial_error - (diff * error_mod))
            self.hesitation_chance = max(0.01, min(0.5, self.initial_hesitation - (diff * hes_mod)))
            
        elif self.difficulty == "Hard":
             pass 


        # --- Movement Logic ---
        
        if random.random() < self.hesitation_chance: return
        self.prediction_timer += 1
        if self.prediction_timer >= self.prediction_interval:
            self.prediction_timer = 0
            is_coming = (self.rect.x > WIDTH // 2 and ball.speed_x > 0) or \
                        (self.rect.x < WIDTH // 2 and ball.speed_x < 0)
            if is_coming:
                t = abs(self.rect.centerx - ball.rect.centerx) / abs(ball.speed_x) if ball.speed_x != 0 else 0
                py = ball.rect.centery + (t * ball.speed_y)
                while py < 0 or py > HEIGHT:
                    if py < 0: py = -py
                    elif py > HEIGHT: py = HEIGHT - (py - HEIGHT)
                self.target_y = py + random.uniform(-self.error_margin, self.error_margin)
            else:
                self.target_y = HEIGHT // 2

        # Add gradual movement instead of instant jumps
        if self.target_y is not None:
            error = self.target_y - self.rect.centery
            move = error * self.smoothing_factor
            
            # Prevent overshooting
            if abs(move) > self.max_speed:
                move = self.max_speed if move > 0 else -self.max_speed
            
            # Move smoothly
            self.rect.centery += int(move)
            
            # Keep within bounds
            if self.rect.top < 0:
                self.rect.top = 0
            if self.rect.bottom > HEIGHT:
                self.rect.bottom = HEIGHT

    def draw(self):
        skin_name = PADDLE_SKINS[current_paddle_skin]
        imgs = assets["paddle"].get(skin_name)
        img = imgs[0] if self.is_left else imgs[1]
        
        # Get color based on skin
        colors = SKIN_COLORS.get(skin_name, (CYAN, PURPLE))
        color = colors[0] if self.is_left else colors[1]

        if img:
            glow_surf = pygame.Surface((self.rect.w + 12, self.rect.h + 12), pygame.SRCALPHA)
            pygame.draw.rect(glow_surf, (*color, 60), (0, 0, self.rect.w + 12, self.rect.h + 12), border_radius=5)
            screen.blit(glow_surf, (self.rect.x - 6, self.rect.y - 6))
            screen.blit(img, self.rect)
        else:
            pygame.draw.rect(screen, color, self.rect, border_radius=3)


class Ball:
    def __init__(self):
        self.trail = []
        self.rect = pygame.Rect(WIDTH // 2 - 10, HEIGHT // 2 - 10, 20, 20)
        self.base_speed = 7 # Increased from 4
        self.speed_x = random.choice([-self.base_speed, self.base_speed])
        self.speed_y = random.choice([-self.base_speed, self.base_speed])
        self.cooldown = 0

    def move(self, match_state):
        self.rect.x += self.speed_x
        self.rect.y += self.speed_y
        if self.cooldown > 0: self.cooldown -= 1

        # Wall collisions
        if (self.rect.top <= 0 or self.rect.bottom >= HEIGHT) and self.cooldown == 0:
            self.speed_y *= -1
            if self.rect.top <= 0: self.rect.top = 1
            if self.rect.bottom >= HEIGHT: self.rect.bottom = HEIGHT - 1
            if abs(self.speed_y) < 2: self.speed_y = 2 if self.speed_y > 0 else -2
            self.cooldown = 3
            audio_manager.play("wall")

        # Check collisions with paddles
        if self.rect.colliderect(match_state.player.rect):
            self.handle_paddle_collision(match_state.player, match_state.particle_system)
        elif self.rect.colliderect(match_state.opponent.rect):
            self.handle_paddle_collision(match_state.opponent, match_state.particle_system)

        self.trail.append(self.rect.center)
        if len(self.trail) > 10: self.trail.pop(0)

    def handle_paddle_collision(self, paddle, particle_system):
        if self.cooldown > 0:
            return
        
        # Normalize hit position to [-1, 1]
        relative_y = (self.rect.centery - paddle.rect.centery) / (paddle.rect.height / 2)
        
        # Physics Fix: Add fuzz to center hits to prevent boring loops
        if abs(relative_y) < 0.05:
            relative_y = random.uniform(-0.1, 0.1)
        
        # Calculate reflection angle (more realistic)
        # Reduced max angle to prevent "vertical bouncing" (stuck ball)
        max_bounce_angle = math.radians(60)  # Max 60 degrees
        bounce_angle = relative_y * max_bounce_angle
        
        # Calculate new speed
        speed = math.sqrt(self.speed_x**2 + self.speed_y**2)
        speed = min(speed * 1.08, 22)  # Cap max speed increased to 22 for adrenaline
        
        # Reverse X direction, apply angle
        direction = 1 if self.rect.centerx < WIDTH // 2 else -1 # Flip based on side
        
        new_vx = direction * speed * math.cos(bounce_angle)
        new_vy = speed * math.sin(bounce_angle)
        
        # Enforce minimum horizontal speed to prevent game stalling
        if abs(new_vx) < 3:
            new_vx = 3 if new_vx > 0 else -3
            
        self.speed_x = new_vx
        self.speed_y = new_vy
        
        # Add paddle velocity influence
        if not paddle.is_ai:
            # Get paddle movement
            keys = pygame.key.get_pressed()
            if paddle.is_left:
                pv = (keys[pygame.K_s] - keys[pygame.K_w]) * 7
            else:
                pv = (keys[pygame.K_DOWN] - keys[pygame.K_UP]) * 7
            self.speed_y += pv * 0.2  # Reduced influence
        
        self.cooldown = 5
        
        audio_manager.play("hit")

        # Particles
        skin_name = PADDLE_SKINS[current_paddle_skin]
        colors = SKIN_COLORS.get(skin_name, (CYAN, PURPLE))
        c = colors[0] if paddle.is_left else colors[1]
        particle_system.emit(self.rect.centerx, self.rect.centery, c, 15)

    def reset(self):
        self.rect.center = (WIDTH // 2, HEIGHT // 2)
        self.speed_x = random.choice([-self.base_speed, self.base_speed])
        self.speed_y = random.choice([-self.base_speed, self.base_speed])
        self.trail = []

    def draw(self):
        for i, pos in enumerate(self.trail):
            alpha = int(255 * (i + 1) / len(self.trail))
            s = pygame.Surface((20, 20), pygame.SRCALPHA)
            pygame.draw.ellipse(s, (255, 255, 255, alpha), (0, 0, 20, 20))
            screen.blit(s, (pos[0]-10, pos[1]-10))

        skin_name = BALL_SKINS[current_ball_skin]
        img = assets["ball"].get(skin_name)
        
        if img:
            glow = pygame.Surface((40, 40), pygame.SRCALPHA)
            c = BALL_COLORS.get(skin_name, WHITE)
            pygame.draw.circle(glow, (*c, 40), (20, 20), 15)
            screen.blit(glow, (self.rect.x - 10, self.rect.y - 10))
            screen.blit(img, self.rect)
        else:
            pygame.draw.ellipse(screen, WHITE, self.rect)

# Draw Helpers
# draw_bg moved to GameRenderer

def draw_line():
    # ... code for line ...
    for i in range(3):
        s = pygame.Surface((4, HEIGHT), pygame.SRCALPHA)
        pygame.draw.line(s, (*WHITE, 30-i*10), (2, 0), (2, HEIGHT), 4-i)
        screen.blit(s, (WIDTH//2-2, 0))
    y=0
    while y<HEIGHT:
        pygame.draw.line(screen, WHITE, (WIDTH//2, y), (WIDTH//2, min(y+15, HEIGHT)), 2)
        y+=25

def draw_hud(match_state):
    p_txt = font.render(str(match_state.player_score), True, CYAN)
    o_txt = font.render(str(match_state.opponent_score), True, PURPLE)
    screen.blit(p_txt, (WIDTH//4, 20))
    screen.blit(o_txt, (WIDTH*3//4, 20))

# Customization Menu
def customize_menu():
    global current_paddle_skin, current_ball_skin
    sel = 0
    options = ["Paddle Skin", "Ball Skin", "Back"]
    
    while True:
        renderer.draw_bg(screen)
        
        t = font.render("CUSTOMIZE", True, WHITE)
        screen.blit(t, (WIDTH//2 - t.get_width()//2, 50))
        
        # Options
        for i, opt in enumerate(options):
            c = YELLOW if i == sel else WHITE
            txt = small_font.render(opt, True, c)
            screen.blit(txt, (WIDTH//2 - txt.get_width()//2, 150 + i*80))
            
            # Value display
            val_txt = ""
            if i == 0: val_txt = f"< {PADDLE_SKINS[current_paddle_skin]} >"
            elif i == 1: val_txt = f"< {BALL_SKINS[current_ball_skin]} >"
            
            if val_txt:
                v = small_font.render(val_txt, True, c)
                screen.blit(v, (WIDTH//2 - v.get_width()//2, 180 + i*80))

        # Preview Section
        preview_y = 400
        
        # Paddle Preview
        p_label = small_font.render("PADDLE:", True, WHITE)
        screen.blit(p_label, (WIDTH//4 - p_label.get_width()//2, preview_y - 40))
        
        # Background box for paddle (vertical)
        paddle_box = pygame.Rect(WIDTH//4 - 30, preview_y, 60, 150)
        pygame.draw.rect(screen, (40, 40, 60), paddle_box, border_radius=5)
        pygame.draw.rect(screen, CYAN, paddle_box, 2, border_radius=5)
        
        p_name = PADDLE_SKINS[current_paddle_skin]
        p_img = assets["preview_paddle"][p_name]
        
        if p_img:
            # Center it in the box
            screen.blit(p_img, (WIDTH//4 - 25, preview_y + 10))
        
        # Ball Preview
        b_label = small_font.render("BALL:", True, WHITE)
        screen.blit(b_label, (WIDTH*3//4 - b_label.get_width()//2, preview_y - 40))
        
        # Background box for ball
        ball_box = pygame.Rect(WIDTH*3//4 - 50, preview_y, 100, 100)
        pygame.draw.rect(screen, (40, 40, 60), ball_box, border_radius=5)
        pygame.draw.rect(screen, PURPLE, ball_box, 2, border_radius=5)
        
        b_name = BALL_SKINS[current_ball_skin]
        b_img = assets["preview_ball"][b_name]
        if b_img:
            # Center it in the box
            screen.blit(b_img, (WIDTH*3//4 - 30, preview_y + 20))

        pygame.display.flip()
        
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit(); sys.exit()
            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_UP: sel = (sel - 1) % 3
                elif event.key == pygame.K_DOWN: sel = (sel + 1) % 3
                elif event.key == pygame.K_LEFT:
                    if sel == 0: current_paddle_skin = (current_paddle_skin - 1) % len(PADDLE_SKINS)
                    elif sel == 1: current_ball_skin = (current_ball_skin - 1) % len(BALL_SKINS)
                elif event.key == pygame.K_RIGHT:
                    if sel == 0: current_paddle_skin = (current_paddle_skin + 1) % len(PADDLE_SKINS)
                    elif sel == 1: current_ball_skin = (current_ball_skin + 1) % len(BALL_SKINS)
                elif event.key == pygame.K_RETURN:
                    if sel == 2: return # Back

def show_menu():
    global game_mode, ai_side, difficulty, sounds_enabled
    sel = 0
    opts = ["2-Player", "AI (Right)", "AI (Left)", "Customize"]
    diffs = ["Easy", "Medium", "Hard"]
    cur_diff = 1
    
    while True:
        renderer.draw_bg(screen)
        
        # Title
        t = font.render("PONG 🏓", True, CYAN)
        screen.blit(t, (WIDTH//2 - t.get_width()//2, 50))
        
        # Mute Status & Instructions
        mute_txt = "Muted" if audio_manager.muted else "Sound On"
        inst = tiny_font.render(f"ARROWS: Nav | ENTER: Select | M: {mute_txt}", True, WHITE)
        screen.blit(inst, (WIDTH//2 - inst.get_width()//2, 100))

        # Draw Buttons
        start_y = 160
        for i, o in enumerate(opts):
            selected = (i == sel)
            # Simple hover simulation (since we use keyboard, selected is effectively hover)
            draw_button(screen, o, WIDTH//2, start_y + i*60, 300, 50, small_font, selected=selected)

        if sel in [1, 2]:
            d = small_font.render(f"Difficulty: < {diffs[cur_diff]} >", True, NEON_BLUE)
            screen.blit(d, (WIDTH//2 - d.get_width()//2, 450))

        pygame.display.flip()

        for event in pygame.event.get():
            if event.type == pygame.QUIT: pygame.quit(); sys.exit()
            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_UP: sel = (sel-1)%len(opts)
                elif event.key == pygame.K_DOWN: sel = (sel+1)%len(opts)
                elif event.key == pygame.K_LEFT and sel in [1,2]: cur_diff = (cur_diff-1)%3
                elif event.key == pygame.K_RIGHT and sel in [1,2]: cur_diff = (cur_diff+1)%3
                elif event.key == pygame.K_m: audio_manager.toggle_mute()
                elif event.key == pygame.K_RETURN:
                    if sel == 3:
                        customize_menu()
                    else:
                        game_mode = "2P" if sel == 0 else "AI"
                        ai_side = "Left" if sel == 1 else "Right" if sel == 2 else None
                        difficulty = diffs[cur_diff]
                        return

def show_game_over(w):
    renderer.draw_bg(screen)
    t = font.render(f"{w} Wins!", True, YELLOW)
    screen.blit(t, (WIDTH//2 - t.get_width()//2, HEIGHT//2-50))
    s = small_font.render("R: Restart | M: Menu", True, WHITE)
    screen.blit(s, (WIDTH//2 - s.get_width()//2, HEIGHT//2+20))
    pygame.display.flip()
    while True:
        for e in pygame.event.get():
            if e.type == pygame.QUIT: pygame.quit(); sys.exit()
            if e.type == pygame.KEYDOWN:
                if e.key == pygame.K_r: return "r"
                if e.key == pygame.K_m: return "m"

async def main():
    # Helper for cleaner state passing
    match_state = MatchState()
    match_state.particle_system = ParticleSystem()

    
    while True:
        show_menu()
        
        if game_mode == "2P":
            match_state.player = Paddle(50, False, is_left=True)
            match_state.opponent = Paddle(WIDTH-65, False, is_left=False)
        else:
            if ai_side == "Left":
                match_state.player = Paddle(50, True, difficulty, True)
                match_state.opponent = Paddle(WIDTH-65, False, is_left=False)
            else:
                match_state.player = Paddle(50, False, is_left=True)
                match_state.opponent = Paddle(WIDTH-65, True, difficulty, False)
        
        match_state.ball = Ball()
        match_state.player_score = 0
        match_state.opponent_score = 0
        
        running = True
        paused = False
        floats = []
        
        while running:
            for e in pygame.event.get():
                if e.type == pygame.QUIT: pygame.quit(); sys.exit()
                if e.type == pygame.KEYDOWN and e.key == pygame.K_p: paused = not paused
            
            if paused:
                clock.tick(60); continue
            
            # Input
            keys = pygame.key.get_pressed()
            if game_mode == "2P":
                match_state.player.move(keys[pygame.K_w], keys[pygame.K_s], match_state)
                match_state.opponent.move(keys[pygame.K_UP], keys[pygame.K_DOWN], match_state)
            else:
                if ai_side == "Left":
                    match_state.player.move(False, False, match_state)
                    match_state.opponent.move(keys[pygame.K_UP], keys[pygame.K_DOWN], match_state)
                else:
                    match_state.player.move(keys[pygame.K_w], keys[pygame.K_s], match_state)
                    match_state.opponent.move(False, False, match_state)
            
            match_state.ball.move(match_state)
            match_state.particle_system.update()
            floats = [f for f in floats if f.update()]
            
            # Score
            sc = False
            if match_state.ball.rect.left <= 0:
                match_state.opponent_score += 1; sc = True
                c = SKIN_COLORS.get(PADDLE_SKINS[current_paddle_skin])[1]
                floats.append(FloatingText("POINT!", WIDTH*3//4, HEIGHT//2-50, c))
            if match_state.ball.rect.right >= WIDTH:
                match_state.player_score += 1; sc = True
                c = SKIN_COLORS.get(PADDLE_SKINS[current_paddle_skin])[0]
                floats.append(FloatingText("POINT!", WIDTH//4, HEIGHT//2-50, c))
            
            if sc:
                audio_manager.play("score")
                match_state.ball.reset()
                
            if match_state.player_score >= 5 or match_state.opponent_score >= 5:
                res = show_game_over("Left" if match_state.player_score >= 5 else "Right")
                if res == "m": running = False
                else:
                    match_state.player_score = 0
                    match_state.opponent_score = 0
                    match_state.ball.reset()
                    floats = []

            # Draw
            renderer.draw_bg(screen)
            draw_line()
            match_state.player.draw()
            match_state.opponent.draw()
            match_state.ball.draw()
            match_state.particle_system.draw()
            for f in floats: f.draw()
            draw_hud(match_state)
            
            pygame.display.flip()
            clock.tick(60)
            await asyncio.sleep(0)

if __name__ == "__main__":
    asyncio.run(main())