import pygame
import os
import sys

def resource_path(relative_path):
    try:
    # PyInstaller creates a temp folder and stores path in _MEIPASS
        base_path = sys._MEIPASS
    except Exception:
        base_path = os.path.abspath(".")

    return os.path.join(base_path, relative_path)

pygame.init()

# --- GRID SETUP ---
cols, rows = 29, 6
block_size = 40
hud_height = 100
vertical_offset_top = block_size * 0.25
vertical_offset_bottom = block_size * -0.25

screen_width = cols * block_size
screen_height = rows * block_size + hud_height
screen = pygame.display.set_mode((screen_width, screen_height))
pygame.display.set_caption("Quiz: State Spaces in Pac-man")

clock = pygame.time.Clock()

# --- MAP LEGEND ---
# 0 = path (walkable)
# 1 = solid block (full)
# 6 = horizontal bar
# 7 = vertical bar

grid_map = [
    [0, 7, 0, 0, 0, 0, 0, 0, 0, 0, 0, 7, (1, "left"), 0, 0, 0, 7, 0, 0, 0, (7,["right"]), (1, "bottom"), (1, "bottom"), (7, ["left", "right"]), 0 ,0 ,0 ,0 ,0],
    [0, 7, 0, 6, 6, 6, 6, 6, 6, 6, 0, 7, (1, "left"), (6, ["bottom"]), 0, (6, ["bottom"]), 7, 0, 6, 6, 6, 6, 6, 6, 6 ,0 ,6 ,6 ,0],
    [0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, (7, ["right"]), 0, 0, 0, 7, 0, 0, 0, 0, 0, 0, 0, 0 ,0 ,0 ,0 ,0],
    [(6, ["top"]), 1, 1, 1, 0, 0, 0, (1, ["bottom"]), (1, ["bottom"]), (1, ["bottom"]), 0, 0, 0, 0, 0, 0, 0, 0, 0, 7, 0, 7, 0, 0, 0 ,(7,"left"),0 ,(1,"bottom") ,(1,"bottom")],
    [0, (6, ["top"]), (6, ["top"]), (6, ["top"]), 0, 6, 6, 6, 6, 6, 0, 6, 6, 6, 6, 6, 6, 6, 0, 7, (6,"bottom"), (7,"top"), 0, (7, "bottom"), 0 ,(6,"right") ,6 ,6 ,6],
    [0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 7, 0, 0, 0, 7, 0 ,0 ,0 ,0 ,0],
]

# --- NEW GRIDS ---
pellet_map = [[1,0,1,1,1,1,0,1,1,1,1,0,0,0,0,0,0,1,0,0,0,0,0,0,1,1,1,1,1],
              [1,0,1,0,0,0,0,0,0,0,1,0,0,0,1,0,0,0,0,0,0,0,0,0,0,0,0,0,0],
              [0,0,1,1,0,0,0,0,0,0,0,0,0,0,1,1,0,1,1,1,1,1,1,1,1,1,1,1,1],
              [0,0,0,0,0,0,1,0,0,0,1,1,0,0,0,0,0,1,1,0,0,0,1,1,1,0,1,0,0],
              [0,0,0,0,1,0,0,0,0,0,1,0,0,0,0,0,0,0,1,0,0,0,1,0,1,0,0,0,0],
              [0,0,0,0,1,1,0,1,1,1,1,0,1,1,1,0,0,0,0,0,0,0,0,0,0,0,0,0,1],
              ]
power_pellet_map = [[0]*cols for _ in range(rows)]
ghost_map = [[0]*cols for _ in range(rows)]

# Power Pellet Positions
power_pellet_map[2][1] = 1
power_pellet_map[4][0] = 1
power_pellet_map[0][6] = 1
power_pellet_map[0][15] = 1
power_pellet_map[0][19] = 1
power_pellet_map[1][25] = 1
power_pellet_map[2][13] = 1
power_pellet_map[5][6] = 1
power_pellet_map[3][15] = 1
power_pellet_map[5][15] = 1
power_pellet_map[3][20] = 1
power_pellet_map[5][22] = 1

# GHOST POSITIONS
ghost_map[5][11] = 1
ghost_map[0][14] = 1
ghost_map[1][28] = 1

# --- PAC-MAN IMAGES ---
pacman_open = pygame.image.load(resource_path("assets/pacman_open.png")).convert_alpha()
pacman_close = pygame.image.load(resource_path("assets/pacman_close.png")).convert_alpha()
pacman_open = pygame.transform.scale(pacman_open, (block_size, block_size))
pacman_close = pygame.transform.scale(pacman_close, (block_size, block_size))

# --- GHOST IMAGES ---
ghost_images = [
    pygame.image.load(resource_path("assets/ghost1.png")).convert_alpha(),
    pygame.image.load(resource_path("assets/ghost3.png")).convert_alpha(),
    pygame.image.load(resource_path("assets/ghost2.png")).convert_alpha(),
]
ghost_images = [pygame.transform.scale(img, (block_size, block_size)) for img in ghost_images]

# --- GHOST DEAD IMAGE ---
ghost_dead_img = pygame.image.load(resource_path("assets/ghost_dead.png")).convert_alpha()
ghost_dead_img = pygame.transform.scale(ghost_dead_img, (block_size, block_size))

# --- PLAYER VARIABLES ---
grid_pos = [0, 2]
direction_angle = 0
mouth_open = True
frame = 0
move_cooldown = 150
last_move_time = 0
font = pygame.font.Font(None, 36)
score = 0

# --- SCARE (move-based) ---
scare_mode = False
scare_moves_remaining = 0

game_over = False
game_won = False  # 🔹 new flag

# Track ghost positions and alive flags
ghost_positions = [(x, y) for y, row in enumerate(ghost_map) for x, val in enumerate(row) if val == 1]
ghost_alive = [True for _ in ghost_positions]

def get_cell_info(cell):
    if isinstance(cell, tuple):
        return cell
    else:
        return (cell, None)

def block_move(direction, curr_cell, next_cell):
    ctype, coff = get_cell_info(curr_cell)
    ntype, noff = get_cell_info(next_cell)
    if ntype in (1, 6, 7):
        return True
    return False

def neighbor_connects(nx, ny, required_direction):
    if not (0 <= nx < cols and 0 <= ny < rows):
        return False
    ncell = grid_map[ny][nx]
    nt, noff = get_cell_info(ncell)
    return nt in (1, 6, 7)

# 🔹 Simple button helper
def draw_button(text, x, y, w, h):
    rect = pygame.Rect(x, y, w, h)
    pygame.draw.rect(screen, "white", rect, border_radius=10)
    label = font.render(text, True, "black")
    screen.blit(label, (x + (w - label.get_width())//2, y + (h - label.get_height())//2))
    return rect

def reset_game():
    global grid_pos, pellet_map, power_pellet_map, ghost_alive, score, scare_mode, scare_moves_remaining, game_over, game_won

    # Reset Pac-Man state
    grid_pos = [0, 2]
    score = 0
    scare_mode = False
    scare_moves_remaining = 0
    game_over = False
    game_won = False
    ghost_alive = [True for _ in ghost_positions]

    # --- Restore the ORIGINAL pellet map ---
    pellet_map = [
        [1,0,1,1,1,1,0,1,1,1,1,0,0,0,0,0,0,1,0,0,0,0,0,0,1,1,1,1,1],
        [1,0,1,0,0,0,0,0,0,0,1,0,0,0,1,0,0,0,0,0,0,0,0,0,0,0,0,0,0],
        [0,0,1,1,0,0,0,0,0,0,0,0,0,0,1,1,0,1,1,1,1,1,1,1,1,1,1,1,1],
        [0,0,0,0,0,0,1,0,0,0,1,1,0,0,0,0,0,1,1,0,0,0,1,1,1,0,1,0,0],
        [0,0,0,0,1,0,0,0,0,0,1,0,0,0,0,0,0,0,1,0,0,0,1,0,1,0,0,0,0],
        [0,0,0,0,1,1,0,1,1,1,1,0,1,1,1,0,0,0,0,0,0,0,0,0,0,0,0,0,1],
    ]

    # --- Restore the ORIGINAL power pellet map ---
    power_pellet_map = [[0]*cols for _ in range(rows)]
    power_pellet_map[2][1] = 1
    power_pellet_map[4][0] = 1
    power_pellet_map[0][6] = 1
    power_pellet_map[0][15] = 1
    power_pellet_map[0][19] = 1
    power_pellet_map[1][25] = 1
    power_pellet_map[2][13] = 1
    power_pellet_map[5][6] = 1
    power_pellet_map[3][15] = 1
    power_pellet_map[5][15] = 1
    power_pellet_map[3][20] = 1
    power_pellet_map[5][22] = 1


# --- GAME LOOP ---
running = True
while running:
    dt = clock.tick(60)
    current_time = pygame.time.get_ticks()

    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False

        # 🔹 Handle Play Again click
        if (game_over or game_won) and event.type == pygame.MOUSEBUTTONDOWN:
            if play_again_rect.collidepoint(event.pos):
                reset_game()

    # --- WIN CHECK ---
    if not game_over and not game_won:
        total_pellets = sum(sum(r) for r in pellet_map) + sum(sum(r) for r in power_pellet_map)
        ghosts_left = any(ghost_alive)
        if total_pellets == 0 and not ghosts_left:
            game_won = True

    # --- GAME OVER / WIN SCREEN ---
    if game_over or game_won:
        screen.fill("black")
        msg = "YOU WIN!" if game_won else "GAME OVER"
        color = "yellow" if game_won else "red"
        msg_text = font.render(msg, True, color)
        screen.blit(msg_text, (screen_width//2 - msg_text.get_width()//2, screen_height//2 - 50))

        # 🔹 Draw Play Again button
        play_again_rect = draw_button("Play Again", screen_width//2 - 100, screen_height//2 + 10, 200, 50)

        pygame.display.flip()
        continue

    # --- MOVEMENT + LOGIC (unchanged) ---
    keys = pygame.key.get_pressed()
    new_x, new_y = grid_pos
    direction = None

    if current_time - last_move_time > move_cooldown:
        if keys[pygame.K_w]:
            new_y -= 1; direction = "up"; direction_angle = 90
        elif keys[pygame.K_s]:
            new_y += 1; direction = "down"; direction_angle = 270
        elif keys[pygame.K_a]:
            new_x -= 1; direction = "left"; direction_angle = 180
        elif keys[pygame.K_d]:
            new_x += 1; direction = "right"; direction_angle = 0

        can_move = True
        if direction is not None:
            if not (0 <= new_x < cols and 0 <= new_y < rows):
                can_move = False
            else:
                curr = grid_map[grid_pos[1]][grid_pos[0]]
                next_cell = grid_map[new_y][new_x]
                if block_move(direction, curr, next_cell):
                    can_move = False

            if can_move:
                grid_pos = [new_x, new_y]
                last_move_time = current_time

                if pellet_map[grid_pos[1]][grid_pos[0]] == 1:
                    pellet_map[grid_pos[1]][grid_pos[0]] = 0
                    score += 10

                if power_pellet_map[grid_pos[1]][grid_pos[0]] == 1:
                    power_pellet_map[grid_pos[1]][grid_pos[0]] = 0
                    scare_mode = True
                    scare_moves_remaining = 17
                    score += 50

                for i, (gx, gy) in enumerate(ghost_positions):
                    if not ghost_alive[i]:
                        continue
                    if (gx, gy) == (new_x, new_y):
                        if scare_mode:
                            ghost_alive[i] = False
                            score += 200
                        else:
                            game_over = True

                if scare_mode:
                    scare_moves_remaining -= 1
                    if scare_moves_remaining <= 0:
                        scare_mode = False
                        scare_moves_remaining = 0

    # --- DRAWING (same as before) ---
    frame += 1
    if frame % 20 == 0:
        mouth_open = not mouth_open

    current_img = pacman_open if mouth_open else pacman_close
    rotated_img = pygame.transform.rotate(current_img, direction_angle)

    pixel_x = grid_pos[0] * block_size + block_size // 2
    pixel_y = grid_pos[1] * block_size + block_size // 2 + hud_height
    if grid_pos[1] in [0, 1]:
        pixel_y += vertical_offset_top
    elif grid_pos[1] in [3, 4]:
        pixel_y -= vertical_offset_top

    screen.fill("black")
    pygame.draw.rect(screen, "darkblue", (0, 0, screen_width, hud_height))

    # --- HUD ---
    text1 = font.render(f"Agent: {grid_pos}", True, "white")
    text2 = font.render(f"Pellets: {sum(sum(r) for r in pellet_map)}", True, "white")
    text3 = font.render(f"Power Pellets: {sum(sum(r) for r in power_pellet_map)}", True, "white")
    text4 = font.render(f"Scare Moves Left: {scare_moves_remaining if scare_mode else 0}", True, "white")
    screen.blit(text1, (20, 10))
    screen.blit(text2, (20, 40))
    screen.blit(text3, (300, 10))
    screen.blit(text4, (300, 40))

    # --- Walls ---
    wall_color = (0, 0, 255)
    extend_amount = 16
    neighbor_reach = block_size // 2

    for y, row in enumerate(grid_map):
        for x, cell_data in enumerate(row):
            rect = pygame.Rect(x * block_size, y * block_size + hud_height, block_size, block_size)
            cell, offset = get_cell_info(cell_data)
            if cell == 1:
                extended_rect = rect.copy()
                if offset:
                    directions = [offset] if isinstance(offset, str) else offset
                    for ext in directions:
                        if ext == "top": extended_rect.y -= extend_amount; extended_rect.h += extend_amount
                        elif ext == "bottom": extended_rect.h += extend_amount
                        elif ext == "left": extended_rect.x -= extend_amount; extended_rect.w += extend_amount
                        elif ext == "right": extended_rect.w += extend_amount
                pygame.draw.rect(screen, wall_color, extended_rect)

            elif cell == 6:
                offsets = offset if isinstance(offset, (list, tuple)) else [offset] if offset else []
                center_y = rect.centery
                if "top" in offsets: center_y = rect.top + block_size // 5
                elif "bottom" in offsets: center_y = rect.bottom - block_size // 5
                left_px = neighbor_reach if neighbor_connects(x-1, y, "right") else 0
                right_px = neighbor_reach if neighbor_connects(x+1, y, "left") else 0
                pygame.draw.rect(screen, wall_color, pygame.Rect(rect.left-left_px, center_y-8, block_size+left_px+right_px, 16))

            elif cell == 7:
                offsets = offset if isinstance(offset, (list, tuple)) else [offset] if offset else []
                center_x = rect.centerx
                if "left" in offsets: center_x = rect.left + block_size // 5
                elif "right" in offsets: center_x = rect.right - block_size // 5
                top_px = neighbor_reach if neighbor_connects(x, y-1, "bottom") else 0
                bottom_px = neighbor_reach if neighbor_connects(x, y+1, "top") else 0
                pygame.draw.rect(screen, wall_color, pygame.Rect(center_x-8, rect.top-top_px, 16, block_size+top_px+bottom_px))

    # --- Pellets ---
    for y, row in enumerate(pellet_map):
        for x, val in enumerate(row):
            if val == 1:
                cx = x*block_size + block_size//2
                cy = y*block_size + block_size//2 + hud_height
                pygame.draw.circle(screen, "white", (cx, cy), 4)

    # --- Power Pellets ---
    for y, row in enumerate(power_pellet_map):
        for x, val in enumerate(row):
            if val == 1:
                cx = x*block_size + block_size//2
                cy = y*block_size + block_size//2 + hud_height
                pygame.draw.circle(screen, "white", (cx, cy), 10)

    # --- Ghosts ---
    for i, (gx, gy) in enumerate(ghost_positions):
        px = gx * block_size
        py = gy * block_size + hud_height
        if ghost_alive[i]:
            screen.blit(ghost_images[i], (px, py))
        else:
            screen.blit(ghost_dead_img, (px, py))

    # --- Pac-Man ---
    rect = rotated_img.get_rect(center=(pixel_x, pixel_y))
    screen.blit(rotated_img, rect.topleft)

    pygame.display.flip()

pygame.quit()
