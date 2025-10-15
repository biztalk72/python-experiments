import pygame
import random
import sys
import time
from enum import Enum

# Initialize Pygame
pygame.init()

# Game Constants
SCREEN_WIDTH = 800
SCREEN_HEIGHT = 600
GRID_SIZE = 20
GRID_WIDTH = SCREEN_WIDTH // GRID_SIZE
GRID_HEIGHT = SCREEN_HEIGHT // GRID_SIZE
SNAKE_SPEED = 10  # Base speed

# Colors
BLACK = (0, 0, 0)
WHITE = (255, 255, 255)
GREEN = (0, 255, 0)
RED = (255, 0, 0)
BLUE = (0, 0, 255)
PURPLE = (128, 0, 128)
YELLOW = (255, 255, 0)
GRAY = (50, 50, 50)
DARK_GREEN = (0, 100, 0)

# Powerup types
class PowerUpType(Enum):
    DOUBLE_POINTS = 1
    SPEED_BOOST = 2
    SLOW_DOWN = 3
    INVINCIBILITY = 4

# Direction enum
class Direction(Enum):
    UP = 1
    DOWN = 2
    LEFT = 3
    RIGHT = 4

class Snake:
    def __init__(self):
        self.reset()
        
    def reset(self):
        self.length = 3
        self.positions = [(SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2)]
        self.direction = random.choice([Direction.UP, Direction.DOWN, Direction.LEFT, Direction.RIGHT])
        self.color = GREEN
        self.score = 0
        self.speed_multiplier = 1.0
        self.is_invincible = False
        self.double_points = False
        self.powerup_end_time = 0
        
    def get_head_position(self):
        return self.positions[0]
    
    def update(self):
        head = self.get_head_position()
        x, y = head
        
        if self.direction == Direction.UP:
            y -= GRID_SIZE
        elif self.direction == Direction.DOWN:
            y += GRID_SIZE
        elif self.direction == Direction.LEFT:
            x -= GRID_SIZE
        elif self.direction == Direction.RIGHT:
            x += GRID_SIZE
            
        # Wrap around screen edges
        if x < 0:
            x = SCREEN_WIDTH - GRID_SIZE
        elif x >= SCREEN_WIDTH:
            x = 0
        if y < 0:
            y = SCREEN_HEIGHT - GRID_SIZE
        elif y >= SCREEN_HEIGHT:
            y = 0
            
        new_head = (x, y)
        
        # Check if snake collides with itself
        if not self.is_invincible and new_head in self.positions[:-1]:
            return False  # Game over
            
        self.positions.insert(0, new_head)
        
        if len(self.positions) > self.length:
            self.positions.pop()
            
        # Check for active powerups
        current_time = time.time()
        if self.powerup_end_time > 0 and current_time > self.powerup_end_time:
            self.speed_multiplier = 1.0
            self.is_invincible = False
            self.double_points = False
            self.color = GREEN
            self.powerup_end_time = 0
            
        return True
    
    def render(self, surface):
        for i, p in enumerate(self.positions):
            color = self.color
            if i == 0:  # Head is slightly darker
                color = DARK_GREEN if self.color == GREEN else self.color
                
            rect = pygame.Rect((p[0], p[1]), (GRID_SIZE, GRID_SIZE))
            pygame.draw.rect(surface, color, rect)
            pygame.draw.rect(surface, BLACK, rect, 1)  # Border
    
    def handle_keys(self, event):
        if event.key == pygame.K_UP and self.direction != Direction.DOWN:
            self.direction = Direction.UP
        elif event.key == pygame.K_DOWN and self.direction != Direction.UP:
            self.direction = Direction.DOWN
        elif event.key == pygame.K_LEFT and self.direction != Direction.RIGHT:
            self.direction = Direction.LEFT
        elif event.key == pygame.K_RIGHT and self.direction != Direction.LEFT:
            self.direction = Direction.RIGHT

class Food:
    def __init__(self):
        self.position = (0, 0)
        self.color = RED
        self.randomize_position()
        
    def randomize_position(self):
        self.position = (
            random.randint(0, GRID_WIDTH - 1) * GRID_SIZE,
            random.randint(0, GRID_HEIGHT - 1) * GRID_SIZE
        )
        
    def render(self, surface):
        rect = pygame.Rect((self.position[0], self.position[1]), (GRID_SIZE, GRID_SIZE))
        pygame.draw.rect(surface, self.color, rect)
        pygame.draw.rect(surface, BLACK, rect, 1)

class PowerUp:
    def __init__(self):
        self.position = (0, 0)
        self.active = False
        self.type = None
        self.color = WHITE
        self.spawn_time = 0
        self.duration = 5  # Powerup duration in seconds
        
    def spawn(self):
        powerup_types = list(PowerUpType)
        self.type = random.choice(powerup_types)
        self.position = (
            random.randint(0, GRID_WIDTH - 1) * GRID_SIZE,
            random.randint(0, GRID_HEIGHT - 1) * GRID_SIZE
        )
        
        # Set color based on powerup type
        if self.type == PowerUpType.DOUBLE_POINTS:
            self.color = BLUE
        elif self.type == PowerUpType.SPEED_BOOST:
            self.color = YELLOW
        elif self.type == PowerUpType.SLOW_DOWN:
            self.color = PURPLE
        elif self.type == PowerUpType.INVINCIBILITY:
            self.color = WHITE
            
        self.active = True
        self.spawn_time = time.time()
        
    def check_expired(self):
        if self.active and time.time() - self.spawn_time > 10:  # Powerup disappears after 10 seconds
            self.active = False
            return True
        return False
    
    def apply_effect(self, snake):
        if self.type == PowerUpType.DOUBLE_POINTS:
            snake.double_points = True
            snake.color = BLUE
        elif self.type == PowerUpType.SPEED_BOOST:
            snake.speed_multiplier = 1.5
            snake.color = YELLOW
        elif self.type == PowerUpType.SLOW_DOWN:
            snake.speed_multiplier = 0.7
            snake.color = PURPLE
        elif self.type == PowerUpType.INVINCIBILITY:
            snake.is_invincible = True
            snake.color = WHITE
            
        snake.powerup_end_time = time.time() + self.duration
        self.active = False
        
    def render(self, surface):
        if self.active:
            rect = pygame.Rect((self.position[0], self.position[1]), (GRID_SIZE, GRID_SIZE))
            pygame.draw.rect(surface, self.color, rect)
            pygame.draw.rect(surface, BLACK, rect, 1)

class SnakeGame:
    def __init__(self):
        self.screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT))
        pygame.display.set_caption('Retro Snake Game')
        
        self.clock = pygame.time.Clock()
        self.font = pygame.font.SysFont('monospace', 24)
        self.big_font = pygame.font.SysFont('monospace', 48)
        
        self.snake = Snake()
        self.food = Food()
        self.powerup = PowerUp()
        
        self.level = 1
        self.score = 0
        self.game_over = False
        self.paused = False
        
        # Timing for powerup spawning
        self.last_powerup_time = 0
        self.powerup_interval = 15  # Seconds between powerup spawns
        
    def handle_events(self):
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                sys.exit()
            elif event.type == pygame.KEYDOWN:
                if event.key == pygame.K_ESCAPE:
                    pygame.quit()
                    sys.exit()
                elif event.key == pygame.K_r and self.game_over:
                    self.reset_game()
                elif event.key == pygame.K_p:
                    self.paused = not self.paused
                elif not self.game_over and not self.paused:
                    self.snake.handle_keys(event)
    
    def update(self):
        if self.paused or self.game_over:
            return
            
        # Maybe spawn a powerup
        current_time = time.time()
        if (not self.powerup.active and 
            current_time - self.last_powerup_time > self.powerup_interval and
            random.random() < 0.3):  # 30% chance per check
            self.powerup.spawn()
            self.last_powerup_time = current_time
            
        # Check for powerup expiration
        self.powerup.check_expired()
        
        # Update snake
        if not self.snake.update():
            self.game_over = True
            return
            
        # Check for collisions
        head_pos = self.snake.get_head_position()
        
        # Food collision
        if head_pos == self.food.position:
            self.snake.length += 1
            points = 10
            
            if self.snake.double_points:
                points *= 2
                
            self.score += points
            
            # Increase difficulty every 100 points
            if self.score // 100 > (self.score - points) // 100:
                self.level += 1
                
            self.food.randomize_position()
            
            # Ensure food doesn't spawn on snake or powerup
            while (self.food.position in self.snake.positions or 
                   (self.powerup.active and self.food.position == self.powerup.position)):
                self.food.randomize_position()
        
        # Powerup collision
        if self.powerup.active and head_pos == self.powerup.position:
            self.powerup.apply_effect(self.snake)
    
    def draw(self):
        self.screen.fill(BLACK)
        
        # Draw grid
        for x in range(0, SCREEN_WIDTH, GRID_SIZE):
            pygame.draw.line(self.screen, GRAY, (x, 0), (x, SCREEN_HEIGHT))
        for y in range(0, SCREEN_HEIGHT, GRID_SIZE):
            pygame.draw.line(self.screen, GRAY, (0, y), (SCREEN_WIDTH, y))
        
        # Draw game elements
        self.snake.render(self.screen)
        self.food.render(self.screen)
        if self.powerup.active:
            self.powerup.render(self.screen)
        
        # Draw UI
        self.draw_ui()
        
        if self.game_over:
            self.draw_game_over()
            
        if self.paused:
            self.draw_paused()
            
        pygame.display.update()
    
    def draw_ui(self):
        # Score
        score_text = self.font.render(f'Score: {self.score}', True, WHITE)
        self.screen.blit(score_text, (10, 10))
        
        # Level
        level_text = self.font.render(f'Level: {self.level}', True, WHITE)
        self.screen.blit(level_text, (10, 40))
        
        # Active powerup display
        if self.snake.powerup_end_time > 0:
            time_left = int(self.snake.powerup_end_time - time.time())
            if time_left > 0:
                if self.snake.double_points:
                    powerup_text = self.font.render(f'Double Points: {time_left}s', True, BLUE)
                    self.screen.blit(powerup_text, (SCREEN_WIDTH - 250, 10))
                elif self.snake.speed_multiplier > 1:
                    powerup_text = self.font.render(f'Speed Boost: {time_left}s', True, YELLOW)
                    self.screen.blit(powerup_text, (SCREEN_WIDTH - 250, 10))
                elif self.snake.speed_multiplier < 1:
                    powerup_text = self.font.render(f'Slow Down: {time_left}s', True, PURPLE)
                    self.screen.blit(powerup_text, (SCREEN_WIDTH - 250, 10))
                elif self.snake.is_invincible:
                    powerup_text = self.font.render(f'Invincible: {time_left}s', True, WHITE)
                    self.screen.blit(powerup_text, (SCREEN_WIDTH - 250, 10))
    
    def draw_game_over(self):
        overlay = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT))
        overlay.set_alpha(180)
        overlay.fill(BLACK)
        self.screen.blit(overlay, (0, 0))
        
        game_over_text = self.big_font.render('GAME OVER', True, RED)
        self.screen.blit(game_over_text, (SCREEN_WIDTH//2 - game_over_text.get_width()//2, SCREEN_HEIGHT//3))
        
        score_text = self.font.render(f'Final Score: {self.score}', True, WHITE)
        self.screen.blit(score_text, (SCREEN_WIDTH//2 - score_text.get_width()//2, SCREEN_HEIGHT//2))
        
        restart_text = self.font.render('Press R to Restart', True, WHITE)
        self.screen.blit(restart_text, (SCREEN_WIDTH//2 - restart_text.get_width()//2, SCREEN_HEIGHT//2 + 50))
    
    def draw_paused(self):
        overlay = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT))
        overlay.set_alpha(180)
        overlay.fill(BLACK)
        self.screen.blit(overlay, (0, 0))
        
        paused_text = self.big_font.render('PAUSED', True, YELLOW)
        self.screen.blit(paused_text, (SCREEN_WIDTH//2 - paused_text.get_width()//2, SCREEN_HEIGHT//3))
        
        continue_text = self.font.render('Press P to Continue', True, WHITE)
        self.screen.blit(continue_text, (SCREEN_WIDTH//2 - continue_text.get_width()//2, SCREEN_HEIGHT//2))
    
    def reset_game(self):
        self.snake.reset()
        self.

import pygame
import sys
import random
import time
from enum import Enum
from typing import List, Tuple, Optional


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


class Colors:
    BLACK = (0, 0, 0)
    WHITE = (255, 255, 255)
    RED = (255, 0, 0)
    GREEN = (0, 255, 0)
    BLUE = (0, 0, 255)
    YELLOW = (255, 255, 0)
    PURPLE = (128, 0, 128)
    CYAN = (0, 255, 255)
    DARK_GREEN = (0, 100, 0)
    GRAY = (100, 100, 100)
    LIGHT_BLUE = (173, 216, 230)
    PINK = (255, 192, 203)
    ORANGE = (255, 165, 0)
    BROWN = (139, 69, 19)


class GameObject:
    def __init__(self, position: Tuple[int, int], color: Tuple[int, int, int], size: int):
        self.position = position
        self.color = color
        self.size = size

    def draw(self, screen):
        pygame.draw.rect(
            screen, 
            self.color, 
            (self.position[0], self.position[1], self.size, self.size)
        )


class Snake:
    def __init__(self, block_size: int, screen_width: int, screen_height: int):
        self.block_size = block_size
        self.screen_width = screen_width
        self.screen_height = screen_height
        self.reset()

    def reset(self):
        """Reset the snake to its initial state."""
        self.length = 3
        self.positions = [(100, 100), (90, 100), (80, 100)]  # Initial positions
        self.direction = Direction.RIGHT
        self.score = 0
        self.speed = 10
        self.last_move_time = time.time()
        self.move_delay = 0.1  # seconds
        self.is_invincible = False
        self.invincible_end_time = 0
        self.double_points = False
        self.double_points_end_time = 0
        self.speed_boost = False
        self.speed_boost_end_time = 0
        self.slow_down = False
        self.slow_down_end_time = 0
        
    def handle_power_up_effects(self):
        """Check and handle any active power-up effects."""
        current_time = time.time()
        
        # Check invincibility
        if self.is_invincible and current_time > self.invincible_end_time:
            self.is_invincible = False
            
        # Check double points
        if self.double_points and current_time > self.double_points_end_time:
            self.double_points = False
            
        # Check speed boost
        if self.speed_boost and current_time > self.speed_boost_end_time:
            self.speed_boost = False
            
        # Check slow down
        if self.slow_down and current_time > self.slow_down_end_time:
            self.slow_down = False

    def get_move_delay(self) -> float:
        """Calculate the current move delay based on speed and power-ups."""
        delay = self.move_delay
        if self.speed_boost:
            delay *= 0.5  # 50% faster
        elif self.slow_down:
            delay *= 1.5  # 50% slower
        return delay

    def get_head_position(self) -> Tuple[int, int]:
        """Get the position of the snake's head."""
        return self.positions[0]

    def turn(self, direction: Direction):
        """Change the snake's direction if it's a valid turn."""
        # Prevent 180-degree turns
        if (direction == Direction.RIGHT and self.direction != Direction.LEFT) or \
           (direction == Direction.LEFT and self.direction != Direction.RIGHT) or \
           (direction == Direction.UP and self.direction != Direction.DOWN) or \
           (direction == Direction.DOWN and self.direction != Direction.UP):
            self.direction = direction

    def move(self) -> bool:
        """Move the snake in its current direction. Returns True if the move was successful."""
        current_time = time.time()
        if current_time - self.last_move_time < self.get_move_delay():
            return False
            
        self.last_move_time = current_time
        
        # Get current head position
        head_x, head_y = self.get_head_position()
        
        # Determine new head position based on direction
        if self.direction == Direction.RIGHT:
            new_head = (head_x + self.block_size, head_y)
        elif self.direction == Direction.LEFT:
            new_head = (head_x - self.block_size, head_y)
        elif self.direction == Direction.DOWN:
            new_head = (head_x, head_y + self.block_size)
        elif self.direction == Direction.UP:
            new_head = (head_x, head_y - self.block_size)
            
        # Insert new head at the beginning of the positions list
        self.positions.insert(0, new_head)
        
        # Remove the tail if we're not growing
        if len(self.positions) > self.length:
            self.positions.pop()
            
        return True

    def grow(self):
        """Increase the length of the snake."""
        self.length += 1

    def check_collision_with_self(self) -> bool:
        """Check if the snake has collided with itself. Returns True if collision detected."""
        if not self.is_invincible:
            head = self.get_head_position()
            # Check if head position exists in rest of the body
            for segment in self.positions[1:]:
                if head == segment:
                    return True
        return False

    def check_collision_with_walls(self) -> bool:
        """Check if the snake has collided with the walls. Returns True if collision detected."""
        if not self.is_invincible:
            head_x, head_y = self.get_head_position()
            return (
                head_x < 0 or
                head_y < 0 or
                head_x >= self.screen_width or
                head_y >= self.screen_height
            )
        return False

    def draw(self, screen):
        """Draw the snake on the screen with a special head color."""
        # Draw the head (first position) with a different color
        head = self.positions[0]
        pygame.draw.rect(
            screen,
            Colors.GREEN if not self.is_invincible else Colors.CYAN,
            (head[0], head[1], self.block_size, self.block_size)
        )
        
        # Draw the body segments
        for position in self.positions[1:]:
            pygame.draw.rect(
                screen,
                Colors.DARK_GREEN if not self.is_invincible else Colors.BLUE,
                (position[0], position[1], self.block_size, self.block_size)
            )

    def apply_power_up(self, power_up_type: PowerUpType):
        """Apply the effect of a power-up."""
        current_time = time.time()
        
        if power_up_type == PowerUpType.DOUBLE_POINTS:
            self.double_points = True
            self.double_points_end_time = current_time + 10  # 10 seconds of double points
            
        elif power_up_type == PowerUpType.SPEED_BOOST:
            self.speed_boost = True
            self.speed_boost_end_time = current_time + 5  # 5 seconds of speed boost
            self.slow_down = False  # Cancel slow down if active
            
        elif power_up_type == PowerUpType.SLOW_DOWN:
            self.slow_down = True
            self.slow_down_end_time = current_time + 5  # 5 seconds of slow down
            self.speed_boost = False  # Cancel speed boost if active
            
        elif power_up_type == PowerUpType.INVINCIBILITY:
            self.is_invincible = True
            self.invincible_end_time = current_time + 8  # 8 seconds of invincibility


class Food(GameObject):
    def __init__(self, position: Tuple[int, int], block_size: int):
        super().__init__(position, Colors.RED, block_size)


class PowerUp(GameObject):
    def __init__(self, position: Tuple[int, int], power_up_type: PowerUpType, block_size: int):
        # Choose color based on power-up type
        color = {
            PowerUpType.DOUBLE_POINTS: Colors.YELLOW,
            PowerUpType.SPEED_BOOST: Colors.BLUE,
            PowerUpType.SLOW_DOWN: Colors.PURPLE,
            PowerUpType.INVINCIBILITY: Colors.CYAN
        }[power_up_type]
        
        super().__init__(position, color, block_size)
        self.type = power_up_type
        self.spawn_time = time.time()
        self.lifetime = 10  # Power-ups disappear after 10 seconds

    def should_despawn(self) -> bool:
        """Check if the power-up should despawn based on its lifetime."""
        return time.time() - self.spawn_time > self.lifetime

    def draw(self, screen):
        """Draw the power-up with a pulsating effect."""
        time_factor = (time.time() - self.spawn_time) % 1  # Pulsate every second
        # Calculate pulsating size
        pulse_size = int(self.size * (0.8 + 0.2 * abs(time_factor - 0.5) * 2))
        offset = (self.size - pulse_size) // 2
        
        # Draw with pulsating effect
        pygame.draw.rect(
            screen,
            self.color,
            (self.position[0] + offset, self.position[1] + offset, pulse_size, pulse_size)
        )


class SnakeGame:
    def __init__(self, width: int = 800, height: int = 600):
        pygame.init()
        pygame.display.set_caption("Retro Snake Game")
        
        self.width = width
        self.height = height
        self.block_size = 20
        self.clock = pygame.time.Clock()
        self.screen = pygame.display.set_mode((width, height))
        
        # Load fonts
        try:
            self.font_small = pygame.font.Font(None, 24)
            self.font_medium = pygame.font.Font(None, 36)
            self.font_large = pygame.font.Font(None, 72)
        except pygame.error:
            # Fallback to default font if loading fails
            print("Warning: Font loading failed, using system default.")
            self.font_small = pygame.font.SysFont("Arial", 24)
            self.font_medium = pygame.font.SysFont("Arial", 36)
            self.font_large = pygame.font.SysFont("Arial", 72)
        
        self.bg_color = Colors.BLACK
        self.border_color = Colors.GRAY
        self.text_color = Colors.WHITE
        
        # Initialize game elements
        self.snake = Snake(self.block_size, width, height)
        self.food = None
        self.power_ups = []
        self.spawn_food()
        
        # Game states
        self.game_over = False
        self.paused = False
        self.high_score = 0
        
        # Power-up spawn parameters
        self.last_power_up_spawn = time.time()
        self.power_up_spawn_delay = 15  # seconds between power-up spawns
        self.power_up_spawn_chance = 0.5  # 50% chance to spawn a power-up

    def spawn_food(self):
        """Spawn food at a random position not occupied by the snake."""
        positions = [
            (x, y)
            for x in range(0, self.width, self.block_size)
            for y in range(0, self.height, self.block_size)
            if (x, y) not in self.snake.positions
        ]
        
        if positions:
            position = random.choice(positions)
            self.food = Food(position, self.block_size)

    def try_spawn_power_up(self):
        """Try to spawn a power-up based on timing and chance."""
        current_time = time.time()
        
        # Check if it's time to try spawning a power-up
        if current_time - self.last_power_up_spawn > self.power_up_spawn_delay:
            self.last_power_up_spawn = current_time
            
            # Only spawn with a certain probability
            if random.random() < self.power_up_spawn_chance:
                # Find a valid position
                positions = [
                    (x, y)
                    for x in range(0, self.width, self.block_size)
                    for y in range(0, self.height, self.block_size)
                    if ((x, y) not in self.snake.positions and 
                        (self.food is None or (x, y) != self.food.position))
                ]
                
                if positions:
                    position = random.choice(positions)
                    power_up_type = random.choice(list(PowerUpType))
                    self.power_ups.append(PowerUp(position, power_up_type, self.block_size))

    def check_food_collision(self):
        """Check if the snake has eaten the food."""
        if self.food and self.snake.get_head_position() == self.food.position:
            self.snake.grow()
            
            # Add score, doubled if the double points power-up is active
            points = 10
            if self.snake.double_points:
                points *= 2
            self.snake.score += points
            
            # Increase snake speed every 5 foods eaten (up to a limit)
            if self.snake.length % 5 == 0 and self.snake.move_delay > 0.05:
                self.snake.move_delay *= 0.9  # Decrease delay by 10%
            
            self.spawn_food()
            return True
        return False

    def check_power_up_collision(self):
        """Check if the snake has collected any power-ups."""
        head_pos = self.snake.get_head_position()
        for i, power_up in enumerate(self.power_ups):
            if head_pos == power_up.position:
                self.snake.apply_power_up(power_up.type)
                self.power_ups.pop(i)
                # Add a small score bonus for collecting power-ups
                self.snake.score += 5
                return True
        return False

    def update

