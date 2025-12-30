import pygame
import sys
import random
import copy

# Initialize pygame
pygame.init()

# Constants
SIZE = 5  # 5x5 grid as shown in the image
TILE_SIZE = 100
GAP = 10
BOARD_SIZE = SIZE * TILE_SIZE + (SIZE - 1) * GAP
WINDOW_SIZE = BOARD_SIZE + 200  # Extra space for UI elements
FPS = 60

# Colors (matching the vibrant colors from the image)
BACKGROUND_COLOR = (30, 70, 120)
GRID_COLOR = (40, 80, 130)
TILE_COLORS = {
    0: (200, 200, 200),
    2: (255, 150, 150),
    4: (180, 100, 255),
    8: (255, 220, 80),
    16: (100, 255, 150),
    32: (80, 200, 255),
    64: (255, 200, 150),
    128: (60, 150, 255),
    256: (200, 180, 150),
    512: (255, 100, 100),
    1024: (100, 100, 255),
    2048: (255, 255, 100),
    4096: (255, 150, 50),
    8192: (150, 255, 100),
    16384: (100, 255, 255),
    32768: (255, 100, 255),
    65536: (255, 255, 255),
}

TEXT_COLOR = (50, 50, 50)
FONT_SIZE = 40
TITLE_FONT_SIZE = 24
UI_FONT_SIZE = 20

# Set up the display
screen = pygame.display.set_mode((WINDOW_SIZE, WINDOW_SIZE))
pygame.display.set_caption("2048 Game")

# Fonts
font = pygame.font.SysFont('Arial', FONT_SIZE, bold=True)
title_font = pygame.font.SysFont('Arial', TITLE_FONT_SIZE, bold=True)
ui_font = pygame.font.SysFont('Arial', UI_FONT_SIZE, bold=True)

class Game2048:
    def __init__(self):
        self.board = [[0 for _ in range(SIZE)] for _ in range(SIZE)]
        self.score = 0
        self.high_score = 0
        self.undo_stack = []
        self.game_over = False
        self.won = False
        self.add_random_tile()
        self.add_random_tile()
        
    def add_random_tile(self):
        """Add a new tile (2 or 4) to a random empty cell"""
        empty_cells = []
        for i in range(SIZE):
            for j in range(SIZE):
                if self.board[i][j] == 0:
                    empty_cells.append((i, j))
        
        if empty_cells:
            i, j = random.choice(empty_cells)
            # 90% chance of 2, 10% chance of 4
            self.board[i][j] = 2 if random.random() < 0.9 else 4
    
    def move_left(self):
        """Move all tiles left and merge"""
        moved = False
        for i in range(SIZE):
            # Remove zeros and create a list of non-zero values
            row = [x for x in self.board[i] if x != 0]
            
            # Merge adjacent tiles
            merged_row = []
            j = 0
            while j < len(row):
                if j + 1 < len(row) and row[j] == row[j + 1]:
                    merged_value = row[j] * 2
                    merged_row.append(merged_value)
                    self.score += merged_value
                    j += 2
                    moved = True
                else:
                    merged_row.append(row[j])
                    j += 1
            
            # Pad with zeros to maintain board size
            while len(merged_row) < SIZE:
                merged_row.append(0)
            
            # Check if row changed
            if self.board[i] != merged_row:
                self.board[i] = merged_row
                moved = True
        
        return moved
    
    def move_right(self):
        """Move all tiles right and merge"""
        moved = False
        for i in range(SIZE):
            # Remove zeros and create a list of non-zero values
            row = [x for x in self.board[i] if x != 0]
            
            # Reverse for right movement
            row.reverse()
            
            # Merge adjacent tiles
            merged_row = []
            j = 0
            while j < len(row):
                if j + 1 < len(row) and row[j] == row[j + 1]:
                    merged_value = row[j] * 2
                    merged_row.append(merged_value)
                    self.score += merged_value
                    j += 2
                    moved = True
                else:
                    merged_row.append(row[j])
                    j += 1
            
            # Pad with zeros and reverse back
            while len(merged_row) < SIZE:
                merged_row.append(0)
            merged_row.reverse()
            
            # Check if row changed
            if self.board[i] != merged_row:
                self.board[i] = merged_row
                moved = True
        
        return moved
    
    def move_up(self):
        """Move all tiles up and merge"""
        moved = False
        for j in range(SIZE):
            # Get column
            col = [self.board[i][j] for i in range(SIZE) if self.board[i][j] != 0]
            
            # Merge adjacent tiles
            merged_col = []
            i = 0
            while i < len(col):
                if i + 1 < len(col) and col[i] == col[i + 1]:
                    merged_value = col[i] * 2
                    merged_col.append(merged_value)
                    self.score += merged_value
                    i += 2
                    moved = True
                else:
                    merged_col.append(col[i])
                    i += 1
            
            # Pad with zeros
            while len(merged_col) < SIZE:
                merged_col.append(0)
            
            # Update column
            for i in range(SIZE):
                if self.board[i][j] != merged_col[i]:
                    self.board[i][j] = merged_col[i]
                    moved = True
        
        return moved
    
    def move_down(self):
        """Move all tiles down and merge"""
        moved = False
        for j in range(SIZE):
            # Get column
            col = [self.board[i][j] for i in range(SIZE) if self.board[i][j] != 0]
            
            # Reverse for down movement
            col.reverse()
            
            # Merge adjacent tiles
            merged_col = []
            i = 0
            while i < len(col):
                if i + 1 < len(col) and col[i] == col[i + 1]:
                    merged_value = col[i] * 2
                    merged_col.append(merged_value)
                    self.score += merged_value
                    i += 2
                    moved = True
                else:
                    merged_col.append(col[i])
                    i += 1
            
            # Pad with zeros and reverse back
            while len(merged_col) < SIZE:
                merged_col.append(0)
            merged_col.reverse()
            
            # Update column
            for i in range(SIZE):
                if self.board[i][j] != merged_col[i]:
                    self.board[i][j] = merged_col[i]
                    moved = True
        
        return moved
    
    def can_move(self):
        """Check if any moves are possible"""
        # Check if there are empty cells
        for i in range(SIZE):
            for j in range(SIZE):
                if self.board[i][j] == 0:
                    return True
        
        # Check if adjacent tiles can be merged
        for i in range(SIZE):
            for j in range(SIZE):
                current = self.board[i][j]
                if current == 0:
                    continue
                
                # Check right neighbor
                if j < SIZE - 1 and self.board[i][j + 1] == current:
                    return True
                
                # Check down neighbor
                if i < SIZE - 1 and self.board[i + 1][j] == current:
                    return True
        
        return False
    
    def check_win(self):
        """Check if player has reached 2048"""
        for i in range(SIZE):
            for j in range(SIZE):
                if self.board[i][j] >= 2048:
                    self.won = True
                    return True
        return False
    
    def save_state(self):
        """Save current state for undo"""
        state = {
            'board': [row[:] for row in self.board],
            'score': self.score
        }
        self.undo_stack.append(state)
        # Limit undo stack to prevent memory issues
        if len(self.undo_stack) > 10:
            self.undo_stack.pop(0)
    
    def undo(self):
        """Undo last move"""
        if len(self.undo_stack) > 0:
            last_state = self.undo_stack.pop()
            self.board = last_state['board']
            self.score = last_state['score']
            self.game_over = False
            self.won = False
            return True
        return False
    
    def reset(self):
        """Reset the game"""
        self.board = [[0 for _ in range(SIZE)] for _ in range(SIZE)]
        self.score = 0
        self.undo_stack = []
        self.game_over = False
        self.won = False
        self.add_random_tile()
        self.add_random_tile()
    
    def draw(self, screen):
        """Draw the game board and UI"""
        # Clear screen
        screen.fill(BACKGROUND_COLOR)
        
        # Draw title
        title_text = title_font.render("2048", True, (255, 255, 255))
        screen.blit(title_text, (10, 10))
        
        # Draw score
        score_text = ui_font.render(f"Score: {self.score}", True, (255, 255, 255))
        screen.blit(score_text, (10, 50))
        
        # Draw high score
        high_score_text = ui_font.render(f"High Score: {self.high_score}", True, (255, 255, 255))
        screen.blit(high_score_text, (10, 80))
        
        # Draw game over or win message
        if self.game_over:
            game_over_text = font.render("Game Over!", True, (255, 255, 255))
            screen.blit(game_over_text, (BOARD_SIZE + 20, 150))
        elif self.won:
            win_text = font.render("You Win!", True, (255, 255, 255))
            screen.blit(win_text, (BOARD_SIZE + 20, 150))
        
        # Draw buttons
        self.draw_button(screen, "New Game", BOARD_SIZE + 20, 250, 150, 40, (100, 200, 100))
        self.draw_button(screen, "Undo", BOARD_SIZE + 20, 300, 150, 40, (200, 100, 100))
        
        # Draw board
        for i in range(SIZE):
            for j in range(SIZE):
                value = self.board[i][j]
                color = TILE_COLORS.get(value, TILE_COLORS[0])
                
                # Draw tile
                x = j * (TILE_SIZE + GAP) + 10
                y = i * (TILE_SIZE + GAP) + 100
                
                pygame.draw.rect(screen, color, (x, y, TILE_SIZE, TILE_SIZE), border_radius=10)
                
                # Draw number
                if value != 0:
                    text_color = TEXT_COLOR
                    if value >= 8:
                        text_color = (255, 255, 255)  # White text for larger numbers
                    
                    # Format number with commas for large values
                    if value >= 1000:
                        text = font.render(f"{value:,}", True, text_color)
                    else:
                        text = font.render(str(value), True, text_color)
                    
                    text_rect = text.get_rect(center=(x + TILE_SIZE // 2, y + TILE_SIZE // 2))
                    screen.blit(text, text_rect)
    
    def draw_button(self, screen, text, x, y, width, height, color):
        """Draw a button"""
        pygame.draw.rect(screen, color, (x, y, width, height), border_radius=8)
        button_text = ui_font.render(text, True, (255, 255, 255))
        text_rect = button_text.get_rect(center=(x + width // 2, y + height // 2))
        screen.blit(button_text, text_rect)
    
    def handle_input(self, event):
        """Handle user input"""
        if event.type == pygame.KEYDOWN:
            if not self.game_over and not self.won:
                # Save state before move for undo
                self.save_state()
                
                moved = False
                if event.key == pygame.K_LEFT:
                    moved = self.move_left()
                elif event.key == pygame.K_RIGHT:
                    moved = self.move_right()
                elif event.key == pygame.K_UP:
                    moved = self.move_up()
                elif event.key == pygame.K_DOWN:
                    moved = self.move_down()
                
                if moved:
                    self.add_random_tile()
                    if self.check_win():
                        print("You won!")
                    elif not self.can_move():
                        self.game_over = True
                        if self.score > self.high_score:
                            self.high_score = self.score
                        print("Game Over!")
            
        elif event.type == pygame.MOUSEBUTTONDOWN:
            mouse_pos = pygame.mouse.get_pos()
            # Check if clicked on New Game button
            if (BOARD_SIZE + 20 <= mouse_pos[0] <= BOARD_SIZE + 170 and 
                250 <= mouse_pos[1] <= 290):
                self.reset()
            # Check if clicked on Undo button
            elif (BOARD_SIZE + 20 <= mouse_pos[0] <= BOARD_SIZE + 170 and 
                  300 <= mouse_pos[1] <= 340):
                if self.undo():
                    self.game_over = False
                    self.won = False

def main():
    clock = pygame.time.Clock()
    game = Game2048()
    
    running = True
    while running:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False
            else:
                game.handle_input(event)
        
        game.draw(screen)
        pygame.display.flip()
        clock.tick(FPS)
    
    pygame.quit()
    sys.exit()

if __name__ == "__main__":
    main()
