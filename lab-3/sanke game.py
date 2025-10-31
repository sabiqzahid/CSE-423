from OpenGL.GL import *
from OpenGL.GLUT import *
from OpenGL.GLU import *
import random, math, time

# -------------------- WINDOW & GRID --------------------
Win_Width, Win_Height = 500, 500
Grid_Size = 20
Cols = Win_Width // Grid_Size
Rows = Win_Height // Grid_Size

# -------------------- GAME VARIABLES --------------------
snake = [{"x": Cols // 2, "y": Rows // 2}]
direction = "RIGHT"
next_direction = "RIGHT"
food = {"x": random.randint(0, Cols-1), "y": random.randint(0, Rows-1), "color": (1,0,0)}
game_over = False
score = 0
base_speed = 150
speed = base_speed
start_time = time.time()

# -------------------- DRAWING HELPERS --------------------
def draw_cell(cell, color=(0,1,0)):
    """Draws a square cell at grid position"""
    glColor3f(*color)
    x, y = cell["x"] * Grid_Size, cell["y"] * Grid_Size
    glBegin(GL_QUADS)
    glVertex2f(x, y)
    glVertex2f(x + Grid_Size, y)
    glVertex2f(x + Grid_Size, y + Grid_Size)
    glVertex2f(x, y + Grid_Size)
    glEnd()

def draw_circle(cx, cy, r, color):
    """Draws a circle for eyes/pupils"""
    glColor3f(*color)
    glBegin(GL_TRIANGLE_FAN)
    glVertex2f(cx, cy)
    for angle in range(0, 361, 15):
        rad = math.radians(angle)
        glVertex2f(cx + math.cos(rad)*r, cy + math.sin(rad)*r)
    glEnd()

# -------------------- VISUALS --------------------
def draw_grid():
    t = (time.time() - start_time) * 10
    glColor3f(0.15, 0.15, 0.15)
    glBegin(GL_LINES)
    for i in range(Cols + 1):
        glVertex2f(i*Grid_Size + math.sin(t*0.01)*5, 0)
        glVertex2f(i*Grid_Size + math.sin(t*0.01)*5, Win_Height)
    for j in range(Rows + 1):
        glVertex2f(0, j*Grid_Size + math.cos(t*0.01)*5)
        glVertex2f(Win_Width, j*Grid_Size + math.cos(t*0.01)*5)
    glEnd()

def draw_snake():
    t = (time.time() - start_time) * 5
    for i, seg in enumerate(snake):
        pulse = (math.sin(t + i) + 1) / 2 * 0.5
        x, y = seg["x"] * Grid_Size, seg["y"] * Grid_Size

        if i == len(snake) - 1:  # Head
            glColor3f(0.2 + pulse, 0.9, 0.2 + pulse)
            glBegin(GL_QUADS)
            glVertex2f(x, y)
            glVertex2f(x + Grid_Size, y)
            glVertex2f(x + Grid_Size, y + Grid_Size)
            glVertex2f(x, y + Grid_Size)
            glEnd()

            # Eyes
            eye_offset = Grid_Size // 4
            if direction in ["UP", "DOWN"]:
                left_eye = (x + eye_offset, y + (Grid_Size - eye_offset if direction=="UP" else eye_offset))
                right_eye = (x + Grid_Size - eye_offset, y + (Grid_Size - eye_offset if direction=="UP" else eye_offset))
            else:
                left_eye = (x + (Grid_Size - eye_offset if direction=="RIGHT" else eye_offset), y + Grid_Size - eye_offset)
                right_eye = (x + (Grid_Size - eye_offset if direction=="RIGHT" else eye_offset), y + eye_offset)

            draw_circle(*left_eye, 3, (1,1,1))   # white
            draw_circle(*right_eye, 3, (1,1,1))  # white
            draw_circle(*left_eye, 1.5, (0,0,0)) # pupil
            draw_circle(*right_eye, 1.5, (0,0,0))# pupil

            # Tongue flicker
            if int(time.time()*5) % 2 == 0:  
                glColor3f(1,0,0)
                glBegin(GL_LINES)
                if direction == "UP":
                    glVertex2f(x + Grid_Size//2, y + Grid_Size)
                    glVertex2f(x + Grid_Size//2, y + Grid_Size + 8)
                elif direction == "DOWN":
                    glVertex2f(x + Grid_Size//2, y)
                    glVertex2f(x + Grid_Size//2, y - 8)
                elif direction == "LEFT":
                    glVertex2f(x, y + Grid_Size//2)
                    glVertex2f(x - 8, y + Grid_Size//2)
                elif direction == "RIGHT":
                    glVertex2f(x + Grid_Size, y + Grid_Size//2)
                    glVertex2f(x + Grid_Size + 8, y + Grid_Size//2)
                glEnd()

        else:  # Body
            color = (0.0 + pulse, 0.5 + i/len(snake), 0.0)
            draw_cell(seg, color)

def draw_food():
    t = (time.time() - start_time) * 6
    glow = (math.sin(t) + 1) / 2
    r, g, b = food["color"]
    draw_cell(food, (r*glow+0.5, g*glow+0.5, b*glow+0.5))

def draw_score():
    glColor3f(1,1,1)
    glWindowPos2f(5, Win_Height - 20)
    text = f"Score: {score}"
    for c in text:
        glutBitmapCharacter(GLUT_BITMAP_HELVETICA_18, ord(c))

def draw_game_over():
    fade = (math.sin((time.time()-start_time)*5)+1)/2
    glColor3f(1, fade, fade)
    glWindowPos2f(Win_Width//2 - 70, Win_Height//2)
    text = "GAME OVER! Press R"
    for c in text:
        glutBitmapCharacter(GLUT_BITMAP_HELVETICA_18, ord(c))

# -------------------- GAME LOGIC --------------------
def move_snake():
    global snake, food, score, game_over, speed
    head = snake[-1].copy()
    if direction == "UP": head["y"] += 1
    elif direction == "DOWN": head["y"] -= 1
    elif direction == "LEFT": head["x"] -= 1
    elif direction == "RIGHT": head["x"] += 1

    if head in snake or head["x"] < 0 or head["x"] >= Cols or head["y"] < 0 or head["y"] >= Rows:
        game_over = True
        return

    snake.append(head)
    if head["x"] == food["x"] and head["y"] == food["y"]:
        score += 1
        spawn_food()
        speed = max(50, base_speed - score*5)
    else:
        snake.pop(0)

def spawn_food():
    global food
    while True:
        f = {"x": random.randint(0, Cols-1), "y": random.randint(0, Rows-1)}
        if f not in snake:
            f["color"] = (random.random(), random.random(), random.random())
            food.update(f)
            break

# -------------------- INPUT HANDLERS --------------------
def keyboard(key, x, y):
    global next_direction
    key = key.decode("utf-8").lower()
    if key == "w" and direction != "DOWN": next_direction = "UP"
    elif key == "s" and direction != "UP": next_direction = "DOWN"
    elif key == "a" and direction != "RIGHT": next_direction = "LEFT"
    elif key == "d" and direction != "LEFT": next_direction = "RIGHT"
    elif key == "r": restart_game()

def restart_game():
    global snake, direction, next_direction, food, game_over, score, speed, start_time
    snake = [{"x": Cols // 2, "y": Rows // 2}]
    direction = next_direction = "RIGHT"
    spawn_food()
    game_over = False
    score = 0
    speed = base_speed
    start_time = time.time()

# -------------------- DISPLAY --------------------
def display():
    glClear(GL_COLOR_BUFFER_BIT)
    draw_grid()
    draw_snake()
    draw_food()
    draw_score()
    if game_over:
        draw_game_over()
    glutSwapBuffers()

# -------------------- TIMER --------------------
def timer(value):
    global direction
    if not game_over:
        direction = next_direction
        move_snake()
    glutPostRedisplay()
    glutTimerFunc(speed, timer, 0)

# -------------------- MAIN --------------------
def main():
    glutInit()
    glutInitDisplayMode(GLUT_DOUBLE | GLUT_RGB)
    glutInitWindowSize(Win_Width, Win_Height)
    glutInitWindowPosition(200, 100)
    glutCreateWindow(b"Snake Game with Head, Eyes & Tongue")
    glClearColor(0,0,0,1)
    glMatrixMode(GL_PROJECTION)
    glLoadIdentity()
    gluOrtho2D(0, Win_Width, 0, Win_Height)
    glutDisplayFunc(display)
    glutKeyboardFunc(keyboard)
    glutTimerFunc(speed, timer, 0)
    glutMainLoop()

if __name__ == "__main__":
    main()
