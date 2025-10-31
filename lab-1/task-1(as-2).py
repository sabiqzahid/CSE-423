import sys
import random
import time
from OpenGL.GL import *
from OpenGL.GLUT import *
from OpenGL.GLU import *

# Game state variables
score = 0
game_over = False
paused = False
diamond = None
catcher_x = 0
catcher_y = 0
catcher_width = 50
catcher_height = 20
diamond_size = 10
diamond_speed = 100  # Pixels per second
diamond_acceleration = 10  # Pixels per second squared
window_width = 800
window_height = 600
last_time = time.time()
button_spacing = 20  # Space between buttons

class Point:
    def __init__(self, x, y):
        self.x = x
        self.y = y

class Diamond:
    def __init__(self, x, y, color):
        self.x = x
        self.y = y
        self.color = color

def find_zone(x1, y1, x2, y2):
    dx = x2 - x1
    dy = y2 - y1
    if abs(dx) >= abs(dy):
        if dx >= 0 and dy >= 0:
            return 0
        elif dx >= 0 and dy < 0:
            return 7
        elif dx < 0 and dy >= 0:
            return 3
        else:
            return 4
    else:
        if dx >= 0 and dy >= 0:
            return 1
        elif dx >= 0 and dy < 0:
            return 6
        elif dx < 0 and dy >= 0:
            return 2
        else:
            return 5

def convert_to_zone0(x, y, zone):
    if zone == 0:
        return x, y
    elif zone == 1:
        return y, x
    elif zone == 2:
        return y, -x
    elif zone == 3:
        return -x, y
    elif zone == 4:
        return -x, -y
    elif zone == 5:
        return -y, -x
    elif zone == 6:
        return -y, x
    elif zone == 7:
        return x, -y
    return x, y

def convert_from_zone0(x, y, zone):
    if zone == 0:
        return x, y
    elif zone == 1:
        return y, x
    elif zone == 2:
        return -y, x
    elif zone == 3:
        return -x, y
    elif zone == 4:
        return -x, -y
    elif zone == 5:
        return -y, -x
    elif zone == 6:
        return y, -x
    elif zone == 7:
        return x, -y
    return x, y

def midpoint_line(x1, y1, x2, y2, color):
    zone = find_zone(x1, y1, x2, y2)
    x1, y1 = convert_to_zone0(x1, y1, zone)
    x2, y2 = convert_to_zone0(x2, y2, zone)
    
    dx = x2 - x1
    dy = y2 - y1
    d = 2 * dy - dx
    incE = 2 * dy
    incNE = 2 * (dy - dx)
    x = x1
    y = y1
    
    glColor3f(*color)
    glBegin(GL_POINTS)
    while x <= x2:
        px, py = convert_from_zone0(x, y, zone)
        glVertex2f(px, window_height - py)  # Adjusted for standard coordinate system
        if d > 0:
            d += incNE
            y += 1
        else:
            d += incE
        x += 1
    glEnd()

def draw_rectangle(x, y, width, height, color):
    glColor3f(*color)
    glBegin(GL_QUADS)
    glVertex2f(x, window_height - y)
    glVertex2f(x + width, window_height - y)
    glVertex2f(x + width, window_height - (y + height))
    glVertex2f(x, window_height - (y + height))
    glEnd()

def draw_diamond(x, y, size, color):
    half_size = size / 2
    midpoint_line(x, y + half_size, x + half_size, y, color)
    midpoint_line(x + half_size, y, x, y - half_size, color)
    midpoint_line(x, y - half_size, x - half_size, y, color)
    midpoint_line(x - half_size, y, x, y + half_size, color)

def draw_left_arrow(x, y, size, color):
    half_size = size / 2
    midpoint_line(x - half_size, y, x + half_size, y + half_size, color)
    midpoint_line(x - half_size, y, x + half_size, y - half_size, color)

def draw_play_pause(x, y, size, color):
    half_size = size / 2
    if paused:
        # Play icon (triangle)
        midpoint_line(x - half_size, y - half_size, x + half_size, y, color)
        midpoint_line(x + half_size, y, x - half_size, y + half_size, color)
        midpoint_line(x - half_size, y + half_size, x - half_size, y - half_size, color)
    else:
        # Pause icon (two bars)
        midpoint_line(x - half_size, y - half_size, x - half_size, y + half_size, color)
        midpoint_line(x + half_size, y - half_size, x + half_size, y + half_size, color)

def draw_cross(x, y, size, color):
    half_size = size / 2
    midpoint_line(x - half_size, y - half_size, x + half_size, y + half_size, color)
    midpoint_line(x - half_size, y + half_size, x + half_size, y - half_size, color)

def aabb_collision(x1, y1, w1, h1, x2, y2, w2, h2):
    return (x1 < x2 + w2 and
            x1 + w1 > x2 and
            y1 < y2 + h2 and
            y1 + h1 > y2)

def reset_game():
    global score, game_over, diamond, diamond_speed, catcher_x
    score = 0
    game_over = False
    diamond_speed = 100
    catcher_x = window_width / 2 - catcher_width / 2
    diamond_x = random.randint(0, window_width - diamond_size)
    diamond = Diamond(diamond_x, window_height, (random.random(), random.random(), random.random()))
    print("Starting Over")

def display():
    global diamond, score, game_over, diamond_speed, last_time
    
    glClear(GL_COLOR_BUFFER_BIT)
    
    # Draw catcher at the bottom
    catcher_color = (1, 0, 0) if game_over else (1, 1, 1)
    draw_rectangle(catcher_x, catcher_y, catcher_width, catcher_height, catcher_color)
    
    # Draw diamond
    if diamond:
        draw_diamond(diamond.x, diamond.y, diamond_size, diamond.color)
    
    # Draw buttons in top-right with spacing
    button_y = window_height - 50
    draw_left_arrow(window_width - 150, button_y, 20, (0, 1, 1))  # Teal restart
    draw_play_pause(window_width - 100 - button_spacing, button_y, 20, (1, 0.5, 0))  # Amber play/pause
    draw_cross(window_width - 50 - 2 * button_spacing, button_y, 20, (1, 0, 0))  # Red exit
    
    # Update game state
    if not paused and not game_over:
        current_time = time.time()
        delta_time = current_time - last_time
        last_time = current_time
        
        if diamond:
            diamond.y -= diamond_speed * delta_time  # Move downward
            diamond_speed += delta_time * diamond_acceleration
            
            if aabb_collision(diamond.x, diamond.y - diamond_size/2, diamond_size, diamond_size,
                            catcher_x, catcher_y, catcher_width, catcher_height):
                score += 1
                print(f"Score: {score}")
                diamond_x = random.randint(0, window_width - diamond_size)
                diamond = Diamond(diamond_x, window_height, (random.random(), random.random(), random.random()))
            elif diamond.y < 0:
                game_over = True
                diamond = None
                print(f"Game Over. Final Score: {score}")
    
    glutSwapBuffers()

def keyboard(key, x, y):
    global catcher_x, paused
    if not game_over and not paused:
        if key == GLUT_KEY_LEFT and catcher_x > 0:
            catcher_x -= 10
        elif key == GLUT_KEY_RIGHT and catcher_x < window_width - catcher_width:
            catcher_x += 10
    glutPostRedisplay()

def mouse(button, state, x, y):
    global paused, game_over
    y = window_height - y  # Convert to OpenGL coordinates
    if button == GLUT_LEFT_BUTTON and state == GLUT_DOWN:
        button_y = window_height - 50
        # Restart button
        if window_width - 170 < x < window_width - 130 and button_y - 20 < y < button_y + 20:
            reset_game()
            return
        # Play/pause button
        if window_width - 120 - button_spacing < x < window_width - 80 - button_spacing and button_y - 20 < y < button_y + Pansybot
            paused = not paused
            return
        # Exit button
        if window_width - 70 - 2 * button_spacing < x < window_width - 30 - 2 * button_spacing and button_y - 20 < y < button_y + 20:
            print(f"Goodbye. Final Score: {score}")
            glutLeaveMainLoop()
            return
    glutPostRedisplay()

def init():
    global catcher_x, catcher_y, diamond
    glClearColor(0, 0, 0, 1)
    glMatrixMode(GL_PROJECTION)
    glLoadIdentity()
    gluOrtho2D(0, window_width, 0, window_height)
    catcher_x = window_width / 2 - catcher_width / 2
    catcher_y = 10  # Catcher at bottom
    diamond_x = random.randint(0, window_width - diamond_size)
    diamond = Diamond(diamond_x, window_height, (random.random(), random.random(), random.random()))

def main():
    glutInit(sys.argv)
    glutInitDisplayMode(GLUT_RGBA | GLUT_DOUBLE)
    glutInitWindowSize(window_width, window_height)
    glutCreateWindow(b"Catch the Diamonds!")
    glutDisplayFunc(display)
    glutIdleFunc(display)
    glutSpecialFunc(keyboard)
    glutMouseFunc(mouse)
    init()
    glutMainLoop()

if __name__ == "__main__":
    main()