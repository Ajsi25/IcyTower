import pygame
import sys
import random
from constants import *
from actors import Player, Platform, Particle, Star, Snowflake
from renderer import Renderer

class IcyTowerGame:
    """Main Game - Icy Tower"""
    
    def __init__(self):
        # Initialize Pygame
        pygame.init()
        self.screen = pygame.display.set_mode((WINDOW_WIDTH, WINDOW_HEIGHT))
        pygame.display.set_caption("🧊 Icy Tower - Jump to the Sky!")
        self.clock = pygame.time.Clock()
        self.renderer = Renderer(self.screen)
        
        # Game state
        self.playing = False  # Are we playing?
        self.game_over = False  # Is game over?
        self.score = 0  # Current score
        self.high_score = 0  # High score
        
        # Game objects
        self.player = None
        self.platforms = []
        self.particles = []
        self.stars = []
        self.snowflakes = []
        
        # Camera (how high we're looking)
        self.camera_y = 0
        
        # Create stars and snow
        self.init_background()
    
    def init_background(self):
        """Create background elements"""
        # Create 80 stars
        self.stars = [Star() for _ in range(80)]
        
        # Create 50 snowflakes
        self.snowflakes = [Snowflake() for _ in range(50)]
    
    def start_game(self):
        """Start game from beginning"""
        # Create player
        self.player = Player(WINDOW_WIDTH // 2 - PLAYER_WIDTH // 2, 
                           WINDOW_HEIGHT - 200)
        
        # Reset state
        self.camera_y = 0
        self.score = 0
        self.particles = []
        self.playing = True
        self.game_over = False
        
        # Create platforms
        self.platforms = []
        
        # First platform (longer)
        start_platform = Platform(WINDOW_WIDTH // 2 - PLATFORM_WIDTH, 
                                 WINDOW_HEIGHT - 100, 
                                 PLATFORM_WIDTH * 2)
        start_platform.touched = True
        self.platforms.append(start_platform)
        
        # Create initial platforms going up
        last_y = WINDOW_HEIGHT - 100
        for i in range(INITIAL_PLATFORMS):
            x = random.randint(50, WINDOW_WIDTH - PLATFORM_WIDTH - 50)
            y = last_y - random.randint(PLATFORM_GAP_MIN, PLATFORM_GAP_MAX)
            width = random.randint(PLATFORM_WIDTH - 20, PLATFORM_WIDTH + 40)
            self.platforms.append(Platform(x, y, width))
            last_y = y
    
    def generate_platforms(self):
        """Generate new platforms above"""
        if self.platforms:
            highest_y = min(p.y for p in self.platforms)
            
            # Generate platforms until we cover area above camera
            while highest_y > self.camera_y - WINDOW_HEIGHT:
                x = random.randint(50, WINDOW_WIDTH - PLATFORM_WIDTH - 50)
                y = highest_y - random.randint(PLATFORM_GAP_MIN, PLATFORM_GAP_MAX)
                width = random.randint(PLATFORM_WIDTH - 20, PLATFORM_WIDTH + 40)
                self.platforms.append(Platform(x, y, width))
                highest_y = y
    
    def remove_old_platforms(self):
        """Remove platforms that are too far below"""
        self.platforms = [p for p in self.platforms 
                         if p.y < self.camera_y + WINDOW_HEIGHT + 100]
    
    def update_camera(self):
        """Update camera to follow player"""
        player_screen_y = self.player.y - self.camera_y
        
        # If player goes up, move camera
        if player_screen_y < CAMERA_THRESHOLD:
            self.camera_y = self.player.y - CAMERA_THRESHOLD
    
    def create_particles(self, x, y):
        """Create snow particles at position"""
        for _ in range(PARTICLE_COUNT):
            self.particles.append(Particle(x, y))
    
    def handle_input(self):
        """Get keyboard input"""
        if not self.playing or self.game_over:
            return
            
        keys = pygame.key.get_pressed()
        
        # Move player
        self.player.move(keys)
        
        # Check for jump
        if keys[pygame.K_SPACE]:
            if not hasattr(self, 'space_pressed') or not self.space_pressed:
                if self.player.jump():
                    # Create particles when jumping
                    self.create_particles(
                        self.player.x + self.player.width // 2,
                        self.player.y + self.player.height
                    )
                self.space_pressed = True
        else:
            self.space_pressed = False
    
    def update(self):
        """Update game logic"""
        
        # Update stars and snow
        for star in self.stars:
            star.update()
        for snowflake in self.snowflakes:
            snowflake.update()
        
        if not self.playing or self.game_over:
            return
        
        # Apply gravity to player
        self.player.apply_gravity()
        
        # Check platform collisions
        landed_platform = self.player.check_platform_collision(self.platforms)
        
        if landed_platform:
            # Add score
            self.score += SCORE_PER_PLATFORM
            
            # Create particles when landing
            self.create_particles(
                landed_platform.x + landed_platform.width // 2,
                landed_platform.y
            )
        
        # Update camera
        self.update_camera()
        
        # Generate new platforms
        self.generate_platforms()
        self.remove_old_platforms()
        
        # Update particles
        self.particles = [p for p in self.particles if p.is_alive()]
        for particle in self.particles:
            particle.update()
        
        # Check if fell off screen (Game Over)
        if self.player.y - self.camera_y > WINDOW_HEIGHT + 100:
            self.game_over = True
            if self.score > self.high_score:
                self.high_score = self.score
    
    def draw(self):
        """Draw everything"""
        
        # Draw background
        self.renderer.draw_background(self.camera_y, self.stars, self.snowflakes)
        
        if not self.playing:
            # Draw menu
            self.renderer.draw_menu(self.high_score)
            
        elif self.game_over:
            # Draw platforms and player
            for platform in self.platforms:
                self.renderer.draw_platform(platform, self.camera_y)
            self.renderer.draw_player(self.player, self.camera_y)
            
            # Draw game over screen
            height = max(0, -self.camera_y / 10)
            self.renderer.draw_game_over(self.score, self.high_score, height)
            
        else:
            # Draw game
            for platform in self.platforms:
                self.renderer.draw_platform(platform, self.camera_y)
            
            for particle in self.particles:
                self.renderer.draw_particle(particle, self.camera_y)
            
            self.renderer.draw_player(self.player, self.camera_y)
            
            # Draw UI
            height = max(0, -self.camera_y / 10)
            self.renderer.draw_ui(self.score, self.high_score, height)
        
        # Update screen
        pygame.display.flip()
    
    def run(self):
        """Main game loop"""
        running = True
        
        while running:
            # Get events
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    running = False
                
                if event.type == pygame.KEYDOWN:
                    if event.key == pygame.K_SPACE:
                        if not self.playing:
                            # Start game
                            self.start_game()
                        elif self.game_over:
                            # Restart game
                            self.start_game()
                    
                    if event.key == pygame.K_ESCAPE:
                        if self.playing and not self.game_over:
                            # Return to menu
                            self.playing = False
            
            # Get keyboard input
            self.handle_input()
            
            # Update game
            self.update()
            
            # Draw everything
            self.draw()
            
            # Control frame rate
            self.clock.tick(FPS)
        
        pygame.quit()
        sys.exit()


# Start game
if __name__ == "__main__":
    game = IcyTowerGame()
    game.run()


