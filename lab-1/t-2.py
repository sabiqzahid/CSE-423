from OpenGL.GL import *
from OpenGL.GLUT import *
from OpenGL.GLU import *
import random
import time

W_Width, W_Height = 900, 700

# Store points and their properties
points = []

# Global state flags
speed = 1.0
blinking = False
frozen = False

# For blinking effect
last_blink_time = time.time()
blink_state = True

# Point object with position, velocity, color
class Point:
    def __init__(self, x, y):
        self.x = x
        self.y = y
        # Random diagonal direction
        self.dx = random.choice([-1, 1])
        self.dy = random.choice([-1, 1])
        # Random color
        self.color = [random.random(), random.random(), random.random()]
        self.visible = True

def draw_point_as_triangle(p):
    """Draws a small triangle instead of a point"""
    size = 5
    if not p.visible:
        return

    glColor3f(*p.color)
    glBegin(GL_TRIANGLES)
    glVertex2f(p.x, p.y)
    glVertex2f(p.x + size, p.y - size)
    glVertex2f(p.x - size, p.y - size)
    glEnd()

def update_points():
    global blink_state, last_blink_time
    if frozen:
        return

    # Blink toggle
    if blinking:
        current_time = time.time()
        if current_time - last_blink_time > 0.5:
            blink_state = not blink_state
            last_blink_time = current_time

    for p in points:
        # Handle blinking
        if blinking:
            p.visible = blink_state
        else:
            p.visible = True

        # Movement
        p.x += p.dx * speed
        p.y += p.dy * speed

        # Wall bouncing
        if p.x <= 0 or p.x >= W_Width:
            p.dx *= -1
        if p.y <= 0 or p.y >= W_Height:
            p.dy *= -1

def display():
    glClear(GL_COLOR_BUFFER_BIT)
    for p in points:
        draw_point_as_triangle(p)
    glutSwapBuffers()

def idle():
    update_points()
    glutPostRedisplay()

def reshape(width, height):
    global W_Width, W_Height
    W_Width, W_Height = width, height
    glViewport(0, 0, width, height)
    glMatrixMode(GL_PROJECTION)
    glLoadIdentity()
    gluOrtho2D(0, width, 0, height)
    glMatrixMode(GL_MODELVIEW)
    glLoadIdentity()

def mouse(button, state, x, y):
    global blinking
    y = W_Height - y  # Flip Y axis
    if state != GLUT_DOWN:
        return

    if button == GLUT_RIGHT_BUTTON:
        # Right click: spawn point
        points.append(Point(x, y))

    elif button == GLUT_LEFT_BUTTON:
        # Left click: toggle blinking
        blinking = not blinking

def keyboard(key, x, y):
    global speed, frozen
    key = key.decode("utf-8")
    if key == ' ':
        # Spacebar: toggle freeze
        frozen = not frozen

def special_keys(key, x, y):
    global speed
    if frozen:
        return
    if key == GLUT_KEY_UP:
        speed += 0.2
    elif key == GLUT_KEY_DOWN:
        speed = max(0.2, speed - 0.2)

def main():
    glutInit()
    glutInitDisplayMode(GLUT_DOUBLE | GLUT_RGB)
    glutInitWindowSize(W_Width, W_Height)
    glutCreateWindow(b"Interactive Point Box")

    glClearColor(0.0, 0.0, 0.0, 1.0)

    glutDisplayFunc(display)
    glutIdleFunc(idle)
    glutReshapeFunc(reshape)
    glutMouseFunc(mouse)
    glutKeyboardFunc(keyboard)
    glutSpecialFunc(special_keys)

    glutMainLoop()

