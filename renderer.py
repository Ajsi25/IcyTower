import pygame
import math
import random
from constants import *

class Renderer:
    """Class that draws everything on screen with beautiful ice effects"""
    
    def __init__(self, screen):
        self.screen = screen
        # Fonts
        self.font_large = pygame.font.Font(None, 82)
        self.font_medium = pygame.font.Font(None, 52)
        self.font_small = pygame.font.Font(None, 38)
        
    def draw_ice_text(self, text, font, pos, color=(255, 255, 255)):
        """Draw text with realistic frozen ice effect"""
        x, y = pos
        
        # Create base text surface
        text_surf = font.render(text, True, (255, 255, 255))
        text_rect = text_surf.get_rect(center=(x, y))
        
        # Layer 1: Deep shadow (dark blue)
        for offset in [(4, 4), (5, 5), (6, 6)]:
            shadow = font.render(text, True, (30, 80, 120))
            shadow_rect = shadow.get_rect(center=(x + offset[0], y + offset[1]))
            surf = pygame.Surface(shadow.get_size(), pygame.SRCALPHA)
            surf.blit(shadow, (0, 0))
            surf.set_alpha(40)
            self.screen.blit(surf, shadow_rect)
        
        # Layer 2: Ice glow (blue glow)
        for offset in [(3, 3), (2, 2), (1, 1), (-1, -1), (1, -1), (-1, 1)]:
            glow = font.render(text, True, (100, 180, 255))
            glow_rect = glow.get_rect(center=(x + offset[0], y + offset[1]))
            surf = pygame.Surface(glow.get_size(), pygame.SRCALPHA)
            surf.blit(glow, (0, 0))
            surf.set_alpha(60)
            self.screen.blit(surf, glow_rect)
        
        # Layer 3: Main ice body (light blue with gradient effect)
        ice_colors = [
            (160, 210, 255),
            (180, 220, 255),
            (200, 235, 255),
            (220, 245, 255)
        ]
        
        for i, ice_color in enumerate(ice_colors):
            ice_text = font.render(text, True, ice_color)
            ice_rect = ice_text.get_rect(center=(x - i*0.5, y - i*0.5))
            self.screen.blit(ice_text, ice_rect)
        
        # Layer 4: Bright highlight (white shine)
        highlight = font.render(text, True, (255, 255, 255))
        highlight_rect = highlight.get_rect(center=(x - 2, y - 2))
        surf = pygame.Surface(highlight.get_size(), pygame.SRCALPHA)
        surf.blit(highlight, (0, 0))
        surf.set_alpha(120)
        self.screen.blit(surf, highlight_rect)
        
        # Layer 5: Static crystal sparkles (no rotation)
        self.add_crystal_sparkles(text_rect)
        
        return text_rect
    
    def add_crystal_sparkles(self, rect):
        """Add static crystal sparkles on text"""
        # Fixed sparkle positions - no animation
        sparkle_positions = [
            (rect.left + 10, rect.top + 5),
            (rect.right - 10, rect.top + 5),
            (rect.centerx, rect.top),
            (rect.left + 5, rect.centery),
            (rect.right - 5, rect.centery),
        ]
        
        for sx, sy in sparkle_positions:
            # Static sparkle size
            size = 2
            
            # Draw sparkle cross
            sparkle_color = (255, 255, 255)
            pygame.draw.line(self.screen, sparkle_color, 
                           (sx - size, sy), (sx + size, sy), 1)
            pygame.draw.line(self.screen, sparkle_color, 
                           (sx, sy - size), (sx, sy + size), 1)
            
            # Center dot
            pygame.draw.circle(self.screen, (220, 240, 255), (int(sx), int(sy)), 1)
    
    def draw_background(self, camera_y, stars, snowflakes):
        """Draw background with gradient, stars and snow"""
        
        height_factor = min(1.0, camera_y / 5000)
        
        # Draw sky gradient
        for y in range(WINDOW_HEIGHT):
            progress = y / WINDOW_HEIGHT
            r = int(135 - 85 * progress - 50 * height_factor)
            g = int(206 - 106 * progress - 50 * height_factor)
            b = int(235 - 85 * progress)
            r = max(20, r)
            g = max(30, g)
            b = max(80, b)
            pygame.draw.line(self.screen, (r, g, b), (0, y), (WINDOW_WIDTH, y))
        
        # Draw stars
        if height_factor > 0.2:
            for star in stars:
                brightness = star.get_brightness()
                alpha = int(brightness * height_factor * 1.5)
                if alpha > 255:
                    alpha = 255
                color = (255, 255, 220, alpha)
                s = pygame.Surface((star.size * 3, star.size * 3), pygame.SRCALPHA)
                center = star.size * 1.5
                pygame.draw.line(s, color, (center, 0), (center, star.size * 3), 1)
                pygame.draw.line(s, color, (0, center), (star.size * 3, center), 1)
                pygame.draw.circle(s, color, (int(center), int(center)), star.size)
                self.screen.blit(s, (star.x - center, star.y - center))
        
        # Draw snowflakes
        for flake in snowflakes:
            color = (255, 255, 255, 200)
            s = pygame.Surface((flake.size * 2, flake.size * 2), pygame.SRCALPHA)
            pygame.draw.circle(s, color, (flake.size, flake.size), flake.size)
            self.screen.blit(s, (int(flake.x), int(flake.y)))
    
    def draw_platform(self, platform, camera_y):
        """Draw ice platform with crystal effects"""
        screen_y = platform.y - camera_y
        
        if -50 < screen_y < WINDOW_HEIGHT + 50:
            ice_light = (220, 240, 255)
            ice_medium = (180, 220, 255)
            ice_dark = (130, 180, 230)
            
            shadow = pygame.Surface((platform.width + 8, 12), pygame.SRCALPHA)
            pygame.draw.ellipse(shadow, (0, 0, 0, 60), (0, 0, platform.width + 8, 12))
            self.screen.blit(shadow, (platform.x - 4, screen_y + platform.height - 2))
            
            for i in range(platform.height):
                progress = i / platform.height
                r = int(ice_light[0] - (ice_light[0] - ice_medium[0]) * progress)
                g = int(ice_light[1] - (ice_light[1] - ice_medium[1]) * progress)
                b = int(ice_light[2] - (ice_light[2] - ice_medium[2]) * progress)
                pygame.draw.line(self.screen, (r, g, b),
                               (platform.x, screen_y + i),
                               (platform.x + platform.width, screen_y + i))
            
            highlight = pygame.Surface((platform.width - 10, 8), pygame.SRCALPHA)
            pygame.draw.rect(highlight, (255, 255, 255, 150), 
                           (0, 0, platform.width - 10, 8), border_radius=4)
            self.screen.blit(highlight, (platform.x + 5, screen_y + 3))
            
            for i in range(int(platform.width // 30) + 1):
                cx = platform.x + 15 + i * 30
                cy = screen_y + 8 + (i % 3) * 3
                pygame.draw.circle(self.screen, (255, 255, 255, 180), 
                                 (int(cx), int(cy)), 2)
                pygame.draw.circle(self.screen, (200, 230, 255, 120), 
                                 (int(cx + 2), int(cy - 2)), 1)
            
            pygame.draw.rect(self.screen, ice_dark,
                           (platform.x, screen_y, platform.width, platform.height),
                           2, border_radius=6)
            
            sparkles = [(0.25, 0.4), (0.5, 0.3), (0.75, 0.5)]
            for sx, sy in sparkles:
                sparkle_x = int(platform.x + platform.width * sx)
                sparkle_y = int(screen_y + platform.height * sy)
                pygame.draw.line(self.screen, (255, 255, 255, 200),
                               (sparkle_x - 3, sparkle_y), 
                               (sparkle_x + 3, sparkle_y), 1)
                pygame.draw.line(self.screen, (255, 255, 255, 200),
                               (sparkle_x, sparkle_y - 3), 
                               (sparkle_x, sparkle_y + 3), 1)
    
    def draw_player(self, player, camera_y):
        """Draw ice character"""
        screen_y = player.y - camera_y
        center_x = player.x + player.width / 2
        
        shadow = pygame.Surface((player.width + 15, 10), pygame.SRCALPHA)
        pygame.draw.ellipse(shadow, (0, 0, 0, 100), (0, 0, player.width + 15, 10))
        self.screen.blit(shadow, (player.x - 7, screen_y + player.height - 2))
        
        body_radius = player.width * 0.5
        body_y = screen_y + player.height * 0.6
        self.draw_ice_sphere(center_x, body_y, body_radius)
        
        head_radius = player.width * 0.4
        head_y = screen_y + player.height * 0.25
        self.draw_ice_sphere(center_x, head_y, head_radius)
        
        eye_y = head_y + 2
        eye_size = 6
        
        if player.facing_right:
            eye1_x = center_x + 5
            eye2_x = center_x + 15
        else:
            eye1_x = center_x - 15
            eye2_x = center_x - 5
        
        for ex in [eye1_x, eye2_x]:
            pygame.draw.circle(self.screen, (200, 240, 255), 
                             (int(ex), int(eye_y)), eye_size)
            pygame.draw.circle(self.screen, (100, 180, 255), 
                             (int(ex + 1), int(eye_y + 1)), 4)
            pygame.draw.circle(self.screen, WHITE, 
                             (int(ex + 2), int(eye_y - 1)), 2)
            pygame.draw.circle(self.screen, (180, 220, 255), 
                             (int(ex), int(eye_y)), eye_size, 1)
        
        mouth_y = head_y + 12
        mouth_points = []
        for i in range(7):
            mx = center_x - 10 + i * 3
            my = mouth_y + math.sin(i * 0.8) * 3
            mouth_points.append((mx, my))
        
        if len(mouth_points) > 1:
            pygame.draw.lines(self.screen, (150, 200, 255), False, mouth_points, 2)
        
        arm_y = screen_y + player.height * 0.5
        
        if player.facing_right:
            self.draw_ice_sphere(center_x + body_radius + 5, arm_y, player.width * 0.15)
            self.draw_ice_sphere(center_x - body_radius - 5, arm_y + 5, player.width * 0.15)
        else:
            self.draw_ice_sphere(center_x - body_radius - 5, arm_y, player.width * 0.15)
            self.draw_ice_sphere(center_x + body_radius + 5, arm_y + 5, player.width * 0.15)
        
        crown_y = head_y - head_radius - 5
        crown_points = [
            (center_x, crown_y - 10),
            (center_x - 8, crown_y),
            (center_x - 4, crown_y - 5),
            (center_x, crown_y),
            (center_x + 4, crown_y - 5),
            (center_x + 8, crown_y),
        ]
        
        for i in range(len(crown_points) - 1):
            pygame.draw.line(self.screen, (180, 220, 255), 
                           crown_points[i], crown_points[i + 1], 3)
        
        for px, py in crown_points:
            pygame.draw.circle(self.screen, (255, 255, 255), (int(px), int(py)), 2)
    
    def draw_ice_sphere(self, x, y, radius):
        """Draw a 3D ice sphere"""
        for i in range(int(radius * 2)):
            for j in range(int(radius * 2)):
                dx = j - radius
                dy = i - radius
                dist = math.sqrt(dx*dx + dy*dy)
                
                if dist <= radius:
                    light_factor = 1 - (dist / radius)
                    angle_factor = 1 - (dx / radius) * 0.5
                    brightness = light_factor * angle_factor
                    
                    r = int(180 + 75 * brightness)
                    g = int(220 + 35 * brightness)
                    b = int(255)
                    r = min(255, r)
                    g = min(255, g)
                    
                    self.screen.set_at((int(x - radius + j), int(y - radius + i)), (r, g, b))
        
        pygame.draw.circle(self.screen, (255, 255, 255), 
                         (int(x - radius * 0.3), int(y - radius * 0.3)), int(radius * 0.25))
        pygame.draw.circle(self.screen, (130, 180, 230), (int(x), int(y)), int(radius), 2)
    
    def draw_particle(self, particle, camera_y):
        """Draw snow particles"""
        screen_y = particle.y - camera_y
        alpha = int((particle.lifetime / PARTICLE_LIFETIME) * 255)
        color = (*particle.color[:3], alpha)
        
        s = pygame.Surface((int(particle.size * 2), int(particle.size * 2)), pygame.SRCALPHA)
        pygame.draw.circle(s, color, (int(particle.size), int(particle.size)), int(particle.size))
        pygame.draw.circle(s, (255, 255, 255, alpha // 2),
                         (int(particle.size * 0.7), int(particle.size * 0.7)),
                         int(particle.size * 0.4))
        self.screen.blit(s, (int(particle.x - particle.size), int(screen_y - particle.size)))
    
    def draw_ui(self, score, high_score, height):
        """Draw UI with ice text"""
        panel = pygame.Surface((WINDOW_WIDTH, 100), pygame.SRCALPHA)
        pygame.draw.rect(panel, (0, 0, 0, 150), (0, 0, WINDOW_WIDTH, 100))
        self.screen.blit(panel, (0, 0))
        
        self.draw_ice_text(f"Score: {score}", self.font_medium, (150, 35))
        self.draw_ice_text(f"Best: {high_score}", self.font_small, (120, 75))
        self.draw_ice_text(f"Height: {int(height)}m", self.font_small, (WINDOW_WIDTH - 150, 35))
    
    def draw_menu(self, high_score):
        """Draw menu with ICE TEXT!"""
        self.draw_ice_text("ICY", self.font_large, (WINDOW_WIDTH // 2, 180))
        self.draw_ice_text("TOWER", self.font_large, (WINDOW_WIDTH // 2, 250))
        
        instructions = [
            ("← → or A D : Move", 380),
            ("SPACE : Jump", 450),
            ("Double Jump!", 510),
            ("Press SPACE to start", 590)
        ]
        
        for text, y_pos in instructions:
            self.draw_ice_text(text, self.font_small, (WINDOW_WIDTH // 2, y_pos))
        
        if high_score > 0:
            self.draw_ice_text(f"High Score: {high_score}", self.font_medium, 
                             (WINDOW_WIDTH // 2, 700))
    
    def draw_game_over(self, score, high_score, height):
        """Draw game over with ice text"""
        overlay = pygame.Surface((WINDOW_WIDTH, WINDOW_HEIGHT), pygame.SRCALPHA)
        pygame.draw.rect(overlay, (0, 0, 0, 180), (0, 0, WINDOW_WIDTH, WINDOW_HEIGHT))
        self.screen.blit(overlay, (0, 0))
        
        self.draw_ice_text("GAME OVER", self.font_large, (WINDOW_WIDTH // 2, 250))
        self.draw_ice_text(f"Score: {score}", self.font_medium, (WINDOW_WIDTH // 2, 350))
        self.draw_ice_text(f"Height: {int(height)}m", self.font_medium, (WINDOW_WIDTH // 2, 420))
        
        if score >= high_score and score > 0:
            self.draw_ice_text("NEW HIGH SCORE!", self.font_medium, (WINDOW_WIDTH // 2, 490))
        elif high_score > 0:
            self.draw_ice_text(f"High Score: {high_score}", self.font_small, (WINDOW_WIDTH // 2, 490))
        
        if (pygame.time.get_ticks() // 500) % 2:
            self.draw_ice_text("Press SPACE to Restart", self.font_medium, (WINDOW_WIDTH // 2, 600))