
import pygame

# ---------------- HELPER CLASSES ----------------

class GameState:
    MENU = "menu"
    PLAYING = "playing"
    PAUSED = "paused"
    GAME_OVER = "game_over"
    CUSTOMIZE = "customize"

class GameRenderer:
    def __init__(self, width, height, colors):
        self.width = width
        self.height = height
        self.colors = colors
        self.bg_surface = None
        self.cache_bg()
    
    def cache_bg(self):
        # Create background once instead of every frame
        self.bg_surface = pygame.Surface((self.width, self.height))
        BG_COLOR_1 = self.colors[0]
        BG_COLOR_2 = self.colors[1]
        
        for y in range(self.height):
            r = y / self.height
            c = (int(BG_COLOR_1[0]*(1-r)+BG_COLOR_2[0]*r), 
                 int(BG_COLOR_1[1]*(1-r)+BG_COLOR_2[1]*r), 
                 int(BG_COLOR_1[2]*(1-r)+BG_COLOR_2[2]*r))
            pygame.draw.line(self.bg_surface, c, (0, y), (self.width, y))
    
    def draw_bg(self, screen):
        if self.bg_surface:
            screen.blit(self.bg_surface, (0, 0))

class AudioManager:
    def __init__(self):
        self.sounds = {}
        self.muted = False
    
    def load_sound(self, name, path):
        try:
            self.sounds[name] = pygame.mixer.Sound(path)
        except:
            self.sounds[name] = None
    
    def play(self, name, volume=1.0):
        if not self.muted and name in self.sounds and self.sounds[name]:
            self.sounds[name].set_volume(volume)
            self.sounds[name].play()
    
    def toggle_mute(self):
        self.muted = not self.muted

def draw_button(screen, text, x, y, width, height, font, selected=False, hover=False):
    YELLOW = (255, 255, 0)
    WHITE = (255, 255, 255)
    NEON_BLUE = (0, 150, 255)
    
    color = YELLOW if selected else NEON_BLUE if hover else WHITE
    bg_color = (40, 40, 60, 200) if not selected else (60, 60, 90, 200)
    
    # Draw background
    button_rect = pygame.Rect(x - width//2, y - height//2, width, height)
    
    s = pygame.Surface((width, height), pygame.SRCALPHA)
    pygame.draw.rect(s, bg_color, (0,0,width,height), border_radius=10)
    screen.blit(s, button_rect)
    
    pygame.draw.rect(screen, color, button_rect, 3, border_radius=10)
    
    # Draw text
    txt = font.render(text, True, color)
    screen.blit(txt, (x - txt.get_width()//2, y - txt.get_height()//2))
    
    return button_rect
