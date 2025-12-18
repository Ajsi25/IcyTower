import pygame
import random
from constants import *

class Player:
    """Personazhi i akullit që kontrollon lojtari"""
    
    def __init__(self, x, y):
        self.x = x
        self.y = y
        self.width = PLAYER_WIDTH
        self.height = PLAYER_HEIGHT
        self.vel_x = 0  
        self.vel_y = 0 
        self.on_ground = False 
        self.jumps_left = 2  
        self.facing_right = True  
        
    def move(self, keys):
        """Lëviz lojtarin majtas-djathtas"""
        self.vel_x = 0
        
        if keys[pygame.K_LEFT] or keys[pygame.K_a]:
            self.vel_x = -PLAYER_SPEED
            self.facing_right = False
            
        if keys[pygame.K_RIGHT] or keys[pygame.K_d]:
            self.vel_x = PLAYER_SPEED
            self.facing_right = True
            
        self.x += self.vel_x
        
        if self.x < -self.width:
            self.x = WINDOW_WIDTH
        elif self.x > WINDOW_WIDTH:
            self.x = -self.width
    
    def jump(self):
        """Bën lojtarin të kërcejë"""
        if self.jumps_left > 0:
            self.vel_y = -JUMP_SPEED
            self.jumps_left -= 1
            self.on_ground = False
            return True
        return False
    
    def apply_gravity(self):
        """Zbaton gravitetin në lojtari"""
        self.vel_y += GRAVITY
        if self.vel_y > MAX_FALL_SPEED:
            self.vel_y = MAX_FALL_SPEED
        self.y += self.vel_y
    
    def check_platform_collision(self, platforms):
        """Kontrollon nëse lojtari është ulur në një platformë"""
        self.on_ground = False
        
        for platform in platforms:
            if self.vel_y > 0: 
                if (self.y + self.height <= platform.y + 15 and
                    self.y + self.height + self.vel_y >= platform.y and
                    self.x + self.width > platform.x and
                    self.x < platform.x + platform.width):
                    
                    self.y = platform.y - self.height
                    self.vel_y = 0
                    self.on_ground = True
                    self.jumps_left = 2
                    
                    if not platform.touched:
                        platform.touched = True
                        return platform
        return None


class Platform:
    """Platforma e akullit"""
    
    def __init__(self, x, y, width=None):
        if width is None:
            width = PLATFORM_WIDTH
        self.x = x
        self.y = y
        self.width = width
        self.height = PLATFORM_HEIGHT
        self.touched = False 


class Particle:
    """Grimcat e dëborës/akullit"""
    
    def __init__(self, x, y):
        self.x = x
        self.y = y
        self.vel_x = random.uniform(-3, 3)
        self.vel_y = random.uniform(-6, -2)
        self.lifetime = PARTICLE_LIFETIME
        self.size = random.randint(3, 7)
        self.color = random.choice([
            (255, 255, 255),
            (220, 240, 255),
            (200, 230, 255)
        ])
        
    def update(self):
        """Përditëson pozicionin e grimcës"""
        self.x += self.vel_x
        self.y += self.vel_y
        self.vel_y += 0.3 
        self.lifetime -= 1
        self.size = max(1, self.size - 0.15)
        
    def is_alive(self):
        """A është ende e gjallë grimca?"""
        return self.lifetime > 0


class Star:
    """Yje në sfond"""
    
    def __init__(self):
        self.x = random.randint(0, WINDOW_WIDTH)
        self.y = random.randint(0, WINDOW_HEIGHT // 2)
        self.size = random.randint(1, 3)
        self.twinkle = random.randint(0, 60)
        
    def update(self):
        self.twinkle = (self.twinkle + 1) % 120
        
    def get_brightness(self):
        """Kthen shkëlqimin e yllit (0-255)"""
        if self.twinkle < 60:
            return int(150 + (self.twinkle / 60) * 105)
        else:
            return int(255 - ((self.twinkle - 60) / 60) * 105)


class Snowflake:
    """Flokët e dëborës që bien"""
    
    def __init__(self):
        self.x = random.randint(0, WINDOW_WIDTH)
        self.y = random.randint(-50, WINDOW_HEIGHT)
        self.speed = random.uniform(0.5, 2)
        self.size = random.randint(2, 5)
        self.drift = random.uniform(-0.5, 0.5)
        
    def update(self):
        """Lëviz flokun e dëborës poshtë"""
        self.y += self.speed
        self.x += self.drift
        
        if self.y > WINDOW_HEIGHT:
            self.y = -10
            self.x = random.randint(0, WINDOW_WIDTH)