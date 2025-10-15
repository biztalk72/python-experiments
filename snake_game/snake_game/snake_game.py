import pygame
import sys
import random
import time
from enum import Enum
from typing import List, Tuple, Optional

# Initialize pygame
pygame.init()

# Define colors
BLACK = (0, 0, 0)
WHITE = (255, 255, 255)
GREEN = (0, 255, 0)
RED = (255, 0, 0)
BLUE = (0, 0, 255)
PURPLE = (128, 0, 128)
YELLOW = (255, 255, 0)
CYAN = (0, 255, 255)
NEON_GREEN = (57, 255, 20)
NEON_PINK = (255, 20, 147)

# Define directions
class Direction(Enum):
    UP = 1
    DOWN = 2
    LEFT = 3
    RIGHT = 4


class PowerUpType(Enum):
    DOUBLE_POINTS = 1
    SPEED_BOOST = 2
    SLOW_DOWN = 3
    INVINCIBILITY = 4


class Snake:
    def __init__(self, x: int, y: int, block_size: int, screen_width: int, screen_height: int):
        """Initialize the snake with starting position and properties."""
        self.block_size = block_size
        self.screen_width = screen_width
        self.screen_height = screen_height
        self.reset(x, y)

    def reset(self, x: int, y: int):
        """Reset the snake to its initial state."""
        self.x = x
        self.y = y
        self.body = [(x, y), (x - self.block_size, y), (x - 2 * self.block_size, y)]
        self.direction = Direction.RIGHT
        self.direction_queue = []
        self.just_eaten = False
        self.invincible = False
        self.invincible_timer = 0
        self.speed_boost = False
        self.speed_boost_timer = 0
        self.slow_down = False
        self.slow_down_timer = 0

    def update(self, dt: float):
        """Update the snake position and handle timer-based effects."""
        # Process the direction queue for smooth controls
        if self.direction_queue and self.can_change_direction_to(self.direction_queue[0]):
            self.direction = self.direction_queue.pop(0)

        # Move the snake
        if self.direction == Direction.RIGHT:
            self.x += self.block_size
        elif self.direction == Direction.LEFT:
            self.x -= self.block_size
        elif self.direction == Direction.UP:
            self.y -= self.block_size
        elif self.direction == Direction.DOWN:
            self.y += self.block_size

        # Update the body
        self.body.insert(0, (self.x, self.y))
        if not self.just_eaten:
            self.body.pop()
        else:
            self.just_eaten = False

        # Update timers for power-ups
        if self.invincible:
            self.invincible_timer -= dt
            if self.invincible_timer <= 0:
                self.invincible = False

        if self.speed_boost:
            self.speed_boost_timer -= dt
            if self.speed_boost_timer <= 0:
                self.speed_boost = False

        if self.slow_down:
            self.slow_down_timer -= dt
            if self.slow_down_timer <= 0:
                self.slow_down = False

    def grow(self):
        """Make the snake grow after eating food."""
        self.just_eaten = True

    def check_collision_with_self(self) -> bool:
        """Check if the snake has collided with itself."""
        return (self.x, self.y) in self.body[1:]

    def check_collision_with_walls(self) -> bool:
        """Check if the snake has collided with the walls."""
        return (
            self.x < 0 
            or self.x >= self.screen_width 
            or self.y < 0 
            or self.y >= self.screen_height
        )

    def check_collision_with_food(self, food_pos: Tuple[int, int]) -> bool:
        """Check if the snake has collided with food."""
        return (self.x, self.y) == food_pos

    def draw(self, screen):
        """Draw the snake on the screen."""
        # Draw the head with a different color
        if self.invincible:
            # Flash between two colors when invincible
            head_color = NEON_PINK if pygame.time.get_ticks() % 400 < 200 else NEON_GREEN
            body_color = NEON_GREEN if pygame.time.get_ticks() % 400 < 200 else NEON_PINK
        elif self.speed_boost:
            head_color = YELLOW
            body_color = BLUE
        elif self.slow_down:
            head_color = CYAN
            body_color = PURPLE
        else:
            head_color = GREEN
            body_color = GREEN
            
        # Draw the head
        pygame.draw.rect(
            screen, 
            head_color, 
            [self.body[0][0], self.body[0][1], self.block_size, self.block_size]
        )
        
        # Draw the body
        for segment in self.body[1:]:
            pygame.draw.rect(
                screen, 
                body_color, 
                [segment[0], segment[1], self.block_size, self.block_size]
            )

    def change_direction(self, new_direction: Direction):
        """Change the snake's direction if valid."""
        # Queue the direction change for responsive controls
        if new_direction not in self.direction_queue:
            self.direction_queue.append(new_direction)
            # Keep queue small
            if len(self.direction_queue) > 2:
                self.direction_queue = self.direction_queue[-2:]

    def can_change_direction_to(self, new_direction: Direction) -> bool:
        """Check if the snake can change to the given direction."""
        if (self.direction == Direction.UP and new_direction == Direction.DOWN) or \
           (self.direction == Direction.DOWN and new_direction == Direction.UP) or \
           (self.direction == Direction.LEFT and new_direction == Direction.RIGHT) or \
           (self.direction == Direction.RIGHT and new_direction == Direction.LEFT):
            return False
        return True

    def apply_power_up(self, power_up_type: PowerUpType, duration: float = 5.0):
        """Apply a power-up effect to the snake."""
        if power_up_type == PowerUpType.INVINCIBILITY:
            self.invincible = True
            self.invincible_timer = duration
        elif power_up_type == PowerUpType.SPEED_BOOST:
            self.speed_boost = True
            self.speed_boost_timer = duration
        elif power_up_type == PowerUpType.SLOW_DOWN:
            self.slow_down = True
            self.slow_down_timer = duration


class Food:
    def __init__(self, block_size: int, screen_width: int, screen_height: int):
        """Initialize the food with properties."""
        self.block_size = block_size
        self.screen_width = screen_width
        self.screen_height = screen_height
        self.x = 0
        self.y = 0
        self.is_special = False
        self.respawn()

    def respawn(self, snake_body: List[Tuple[int, int]] = None):
        """Spawn food at a random location not occupied by the snake."""
        max_x = (self.screen_width - self.block_size) // self.block_size
        max_y = (self.screen_height - self.block_size) // self.block_size
        
        while True:
            self.x = random.randint(0, max_x) * self.block_size
            self.y = random.randint(0, max_y) * self.block_size
            
            # Make sure food doesn't spawn on the snake
            if snake_body and (self.x, self.y) not in snake_body:
                break
            elif not snake_body:
                break
        
        # 20% chance for special food
        self.is_special = random.random() < 0.2
        
        # Random power-up type for special food
        if self.is_special:
            self.power_up_type = random.choice(list(PowerUpType))
        else:
            self.power_up_type = None

    def draw(self, screen):
        """Draw the food on the screen."""
        if self.is_special:
            # Different colors for different power-ups
            if self.power_up_type == PowerUpType.DOUBLE_POINTS:
                color = YELLOW
            elif self.power_up_type == PowerUpType.SPEED_BOOST:
                color = BLUE
            elif self.power_up_type == PowerUpType.SLOW_DOWN:
                color = PURPLE
            elif self.power_up_type == PowerUpType.INVINCIBILITY:
                color = CYAN
            
            # Make special food pulsate
            size_mod = int(abs(pygame.time.get_ticks() % 1000 - 500) / 250)
            pygame.draw.rect(screen, color, [
                self.x - size_mod, 
                self.y - size_mod, 
                self.block_size + size_mod*2, 
                self.block_size + size_mod*2
            ])
        else:
            # Regular food
            pygame.draw.rect(screen, RED, [
                self.x, 
                self.y, 
                self.block_size, 
                self.block_size
            ])


class SnakeGame:
    def __init__(self, width: int = 800, height: int = 600):
        """Initialize the game with screen dimensions."""
        self.width = width
        self.height = height
        self.block_size = 20
        
        # Set up the display
        self.screen = pygame.display.set_mode((width, height))
        pygame.display.set_caption('Retro Snake Game')
        
        # Load font for text
        self.font = pygame.font.SysFont('Consolas', 24)
        self.big_font = pygame.font.SysFont('Consolas', 48)
        
        # Set up the clock for timing
        self.clock = pygame.time.Clock()
        
        # Initialize game objects
        self.snake = Snake(
            width // 2, 
            height // 2, 
            self.block_size, 
            width, 
            height
        )
        self.food = Food(self.block_size, width, height)
        
        # Game state variables
        self.score = 0
        self.game_over = False
        self.paused = False
        
        # Difficulty settings
        self.base_speed = 5  # Moves per second
        self.current_speed = self.base_speed
        self.difficulty_increase_rate = 0.2  # Speed increase per food eaten
        
        # Power-up variables
        self.double_points_active = False
        self.double_points_timer = 0
        
        # Load sounds
        pygame.mixer.init()
        try:
            self.eat_sound = pygame.mixer.Sound('eat.wav')
            self.game_over_sound = pygame.mixer.Sound('game_over.wav')
            self.power_up_sound = pygame.mixer.Sound('power_up.wav')
        except:
            # If sound files aren't available, create dummy sounds
            self.eat_sound = self._dummy_sound()
            self.game_over_sound = self._dummy_sound()
            self.power_up_sound = self._dummy_sound()
    
    def _dummy_sound(self):
        """Create a dummy sound object when sound files aren't available."""
        class DummySound:
            def play(self): pass
        return DummySound()
    
    def reset_game(self):
        """Reset the game to its initial state."""
        self.snake.reset(self.width // 2, self.height // 2)
        self.food.respawn(self.snake.body)
        self.score = 0
        self.game_over = False
        self.paused = False
        self.current_speed = self.base_speed
        self.double_points_active = False
        self.double_points_timer = 0
    
    def handle_events(self):
        """Process game events."""
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                return False
            
            if event.type == pygame.KEYDOWN:
                if self.game_over:
                    if event.key == pygame.K_RETURN:
                        self.reset_game()
                elif event.key == pygame.K_p:
                    self.paused = not self.paused
                elif event.key == pygame.K_UP:
                    self.snake.change_direction(Direction.UP)
                elif event.key == pygame.K_DOWN:
                    self.snake.change_direction(Direction.DOWN)
                elif event.key == pygame.K_LEFT:
                    self.snake.change_direction(Direction.LEFT)
                elif event.key == pygame.K_RIGHT:
                    self.snake.change_direction(Direction.RIGHT)
        return True
    
    def update(self, dt: float):
        """Update game state."""
        if self.game_over or self.paused:
            return
        
        # Update snake
        self.snake.update(dt)
        
        # Check collisions
        if not self.snake.invincible and (
            self.snake.check_collision_with_self() or 
            self.snake.check_collision_with_walls()
        ):
            self.game_over = True
            self.game_over_sound.play()
            return
        
        # Check if snake ate food
        if self.snake.check_collision_with_food((self.food.x, self.food.y)):
            self.snake.grow()
            
            # Calculate points
            points = 10
            if self.food.is_special and self.food.power_up_type == PowerUpType.DOUBLE_POINTS:
                self.double_points_active = True
                self.double_points_timer = 10.0  # 10 seconds of double points
                self.power_up_sound.play()
            elif self.double_points_active:
                points *= 2
            
            # Apply power-up if special food
            if self.food.is_special:
                if self.food.power_up_type != PowerUpType.DOUBLE_POINTS:
                    self.snake.apply_power_up(self.food.power_up_type)
                    self.power_up_sound.play()
                    
            # Update score and respawn food
            self.score += points
            self.food.respawn(self.snake.body)
            self.eat_sound.play()
            
            # Increase difficulty
            if not self.snake.slow_down:
                self.current_speed += self.difficulty_increase_rate
        
        # Update power-up timers
        if self.double_points_active:
            self.double_points_timer -= dt
            if self.double_points_timer <= 0:
                self.double_points_active

