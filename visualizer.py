import pygame
import subprocess
import os
import time

pygame.init()
pygame.font.init()

# ================= BASIC SETTINGS =================
CELL_SIZE = 70
MARGIN = 2
GRID_SIZE = 10  # change for bigger maze (10x10 or 12x12)

# Colors
WHITE = (255, 255, 255)
BLACK = (40, 40, 40)
BLUE = (50, 150, 255)
GREEN = (0, 200, 0)
RED = (200, 0, 0)
GREY = (220, 220, 220)
DARK_GREY = (180, 180, 180)

FONT = pygame.font.SysFont("Arial", 18)

# Buttons
BUTTON_HEIGHT = 36
BUTTON_PADDING = 10
WINDOW_PADDING = 10

# ================ INITIALIZE MAZE =================
maze = [[0 for _ in range(GRID_SIZE)] for _ in range(GRID_SIZE)]
path = []
is_animating = False
anim_index = 0
message = "Left click = wall, Right click = erase, Save & Solve!"

# ================ FUNCTIONS =======================

def draw_button(screen, rect, text, active=True):
    color = DARK_GREY if not active else GREY
    pygame.draw.rect(screen, color, rect)
    pygame.draw.rect(screen, BLACK, rect, 2)
    txt = FONT.render(text, True, BLACK)
    tx = rect.x + (rect.width - txt.get_width())//2
    ty = rect.y + (rect.height - txt.get_height())//2
    screen.blit(txt, (tx, ty))

def draw_maze(screen, top_left_x, top_left_y):
    rows, cols = GRID_SIZE, GRID_SIZE
    for i in range(rows):
        for j in range(cols):
            val = maze[i][j]
            color = WHITE if val == 0 else BLACK
            rect = pygame.Rect(
                top_left_x + j*(CELL_SIZE+MARGIN),
                top_left_y + i*(CELL_SIZE+MARGIN),
                CELL_SIZE, CELL_SIZE
            )
            pygame.draw.rect(screen, color, rect)
            pygame.draw.rect(screen, BLACK, rect, 1)
    # start & end
    pygame.draw.rect(screen, GREEN, (
        top_left_x, top_left_y, CELL_SIZE, CELL_SIZE
    ))
    pygame.draw.rect(screen, RED, (
        top_left_x + (cols-1)*(CELL_SIZE+MARGIN),
        top_left_y + (rows-1)*(CELL_SIZE+MARGIN),
        CELL_SIZE, CELL_SIZE
    ))

    # draw path animation
    if path:
        draw_len = anim_index if anim_index <= len(path) else len(path)
        for k in range(draw_len):
            x, y = path[k]
            rect = pygame.Rect(
                top_left_x + y*(CELL_SIZE+MARGIN),
                top_left_y + x*(CELL_SIZE+MARGIN),
                CELL_SIZE, CELL_SIZE
            )
            pygame.draw.rect(screen, BLUE, rect)
            pygame.draw.rect(screen, BLACK, rect, 1)

def save_maze():
    global message
    try:
        with open("maze.txt", "w") as f:
            f.write(str(GRID_SIZE) + "\n")
            for row in maze:
                f.write(" ".join(map(str, row)) + "\n")
        message = "Maze saved to maze.txt ✅"
        return True
    except Exception as e:
        message = f"Error saving maze: {e}"
        return False

def compile_and_run_solver():
    global message
    if not save_maze():
        return False

    cpp_file = "maze_solver.cpp"
    if not os.path.exists(cpp_file):
        message = "maze_solver.cpp not found!"
        return False

    try:
        compile_cmd = ["g++", cpp_file, "-o", "maze_solver"]
        c = subprocess.run(compile_cmd, capture_output=True, text=True)
        if c.returncode != 0:
            message = "Compile error!"
            return False
    except Exception as e:
        message = f"Compiler error: {e}"
        return False

    try:
        exe = "maze_solver.exe" if os.name == "nt" else "./maze_solver"
        run = subprocess.run([exe], capture_output=True, text=True, timeout=10)
        if run.returncode == 0:
            message = "Solver executed successfully ✅"
            return True
        else:
            message = "Solver failed!"
            return False
    except Exception as e:
        message = f"Error running solver: {e}"
        return False

def read_path():
    global message
    if not os.path.exists("path.txt"):
        message = "path.txt not found!"
        return []
    with open("path.txt", "r") as f:
        lines = [line.strip() for line in f if line.strip()]
        if "No path found" in lines[0]:
            message = "No path found!"
            return []
        pts = []
        start = 1 if not lines[0][0].isdigit() else 0
        for ln in lines[start:]:
            x, y = map(int, ln.split())
            pts.append((x, y))
        message = "Path loaded successfully ✅"
        return pts

# ================= MAIN LOOP ======================
def main():
    global maze, path, anim_index, is_animating, message

    rows = cols = GRID_SIZE
    win_w = cols*(CELL_SIZE+MARGIN) + 2*WINDOW_PADDING
    win_h = rows*(CELL_SIZE+MARGIN) + 120
    screen = pygame.display.set_mode((win_w, win_h))
    pygame.display.set_caption("Interactive Maze Solver Visualizer")

    # buttons
    btn_w = 150
    top_y = rows*(CELL_SIZE+MARGIN) + WINDOW_PADDING
    btn_draw = pygame.Rect(WINDOW_PADDING, top_y, btn_w, BUTTON_HEIGHT)
    btn_save = pygame.Rect(WINDOW_PADDING + btn_w + BUTTON_PADDING, top_y, btn_w, BUTTON_HEIGHT)
    btn_run = pygame.Rect(WINDOW_PADDING + 2*(btn_w + BUTTON_PADDING), top_y, btn_w, BUTTON_HEIGHT)
    btn_visual = pygame.Rect(WINDOW_PADDING + 3*(btn_w + BUTTON_PADDING), top_y, btn_w, BUTTON_HEIGHT)
    btn_reset = pygame.Rect(WINDOW_PADDING + 4*(btn_w + BUTTON_PADDING), top_y, btn_w, BUTTON_HEIGHT)

    clock = pygame.time.Clock()
    anim_delay = 0.25
    last_time = 0

    running = True
    while running:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False

            elif event.type == pygame.MOUSEBUTTONDOWN:
                mx, my = event.pos
                # inside grid?
                gx = (mx - WINDOW_PADDING) // (CELL_SIZE + MARGIN)
                gy = (my - WINDOW_PADDING) // (CELL_SIZE + MARGIN)
                if 0 <= gx < GRID_SIZE and 0 <= gy < GRID_SIZE:
                    if event.button == 1:  # left = wall
                        if (gy, gx) not in [(0,0),(GRID_SIZE-1,GRID_SIZE-1)]:
                            maze[gy][gx] = 1
                    elif event.button == 3:  # right = erase
                        maze[gy][gx] = 0

                # buttons
                if btn_save.collidepoint(mx, my):
                    save_maze()

                elif btn_run.collidepoint(mx, my):
                    if compile_and_run_solver():
                        path.clear()
                        path.extend(read_path())
                        anim_index = 0
                        is_animating = False

                elif btn_visual.collidepoint(mx, my):
                    if not path:
                        message = "No path found or loaded."
                    else:
                        anim_index = 0
                        is_animating = True
                        last_time = time.time()
                        message = "Visualizing path..."

                elif btn_reset.collidepoint(mx, my):
                    maze = [[0 for _ in range(GRID_SIZE)] for _ in range(GRID_SIZE)]
                    path.clear()
                    anim_index = 0
                    is_animating = False
                    message = "Maze cleared."

        # animation frame
        if is_animating and path:
            now = time.time()
            if now - last_time >= anim_delay:
                last_time = now
                anim_index += 1
                if anim_index > len(path):
                    is_animating = False
                    message = "Animation complete ✅"

        screen.fill(WHITE)
        draw_maze(screen, WINDOW_PADDING, WINDOW_PADDING)

        # draw buttons
        draw_button(screen, btn_save, "Save Maze")
        draw_button(screen, btn_run, "Run Solver")
        draw_button(screen, btn_visual, "Visualize Path")
        draw_button(screen, btn_reset, "Reset")

        # message
        msg_surf = FONT.render(message, True, BLACK)
        screen.blit(msg_surf, (WINDOW_PADDING, win_h - 40))

        pygame.display.flip()
        clock.tick(30)

    pygame.quit()

if __name__ == "__main__":
    main()
