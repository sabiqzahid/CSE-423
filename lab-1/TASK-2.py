from OpenGL.GL import *
from OpenGL.GLUT import *
from OpenGL.GLU import *

import random
import time

# Initial window size
Win_width, Win_height = 900, 700

# Store all animated Sqr_points_dic using a dictionary (id -> Point)
Sqr_points_dic = {}
Sqr_point_unque_id = 0 #keys

# Animation controls
Moving_spd = 1
Sparkling_Sqr_points = False #blinking active naki na
Pause_bar = False

# Blinking logic
Sparkling_state = True #blinking on/off
prev_sparkle_time = time.time()

# Define a single point object
class Point:
    def __init__(self, x, y):
        self.x = x
        self.y = y
        self.diagonal_x = random.choice([-1, 1])  # Horizontal direction #diagonal movement x
        self.diagonal_y = random.choice([-1, 1])  # Vertical direction   #diagonal movement y
        self.color = [random.random(), random.random(), random.random()] #random color generating
        self.present = True

def making_Sqr_points(points):
    if not points.present: #skips if false
        return

    half_size = 6

    glColor3f(*points.color) #random color chosen
    glBegin(GL_TRIANGLES)

    # First part of the triangle
    glVertex2f(points.x - half_size, points.y - half_size)  
    glVertex2f(points.x + half_size, points.y - half_size)  
    glVertex2f(points.x + half_size, points.y + half_size)  

    # Second part of the triangle
    glVertex2f(points.x + half_size, points.y + half_size)  
    glVertex2f(points.x - half_size, points.y + half_size)  
    glVertex2f(points.x - half_size, points.y - half_size)  

    glEnd()

def update_all_points():
    global Sparkling_state
    global prev_sparkle_time
    
    #blinking annimation handler
    if Sparkling_Sqr_points:
        if time.time() - prev_sparkle_time > 0.1:
            Sparkling_state = not Sparkling_state #blinking off/on
            prev_sparkle_time = time.time() #updating with new time

    if Pause_bar:
        return
    
    # Move and bounce each point
    for points in Sqr_points_dic.values():
        if Sparkling_Sqr_points:
            points.present=Sparkling_state
        else:
            points.present=True
        #if blinking state is on, the point is visible when sparkling state is true
        points.x += points.diagonal_x * Moving_spd
        points.y += points.diagonal_y * Moving_spd

        # Bounce off left or right walls
        if points.x <= 0 or points.x >= Win_width:
            points.diagonal_x *= -1

        # Bounce off top or bottom walls
        if points.y <= 0 or points.y >= Win_height:
            points.diagonal_y *= -1

def display():
    glClear(GL_COLOR_BUFFER_BIT)
    for points in Sqr_points_dic.values():
        making_Sqr_points(points)
    glutSwapBuffers()

def idle():
    update_all_points()
    glutPostRedisplay()

def reshape(w, h):
    global Win_width
    global Win_height
    Win_width, Win_height = w, h

    glViewport(0, 0, w, h)
    glMatrixMode(GL_PROJECTION)
    glLoadIdentity()
    gluOrtho2D(0, w, 0, h)
    glMatrixMode(GL_MODELVIEW)
    glLoadIdentity()

def handle_mouse(button, state, x, y):
    global Sparkling_Sqr_points
    global Sqr_point_unque_id
    y = Win_height - y  # Flip Y to OpenGL coordinates

    if state != GLUT_DOWN:
        return

    if button == GLUT_RIGHT_BUTTON:
        # Right click = create new point
        Sqr_points_dic[Sqr_point_unque_id] = Point(x, y)
        Sqr_point_unque_id += 1

    elif button == GLUT_LEFT_BUTTON:
        # Left click = toggle blinking
        Sparkling_Sqr_points = not Sparkling_Sqr_points

def handle_keyboard(key, x, y):
    """Spacebar = pause/resume motion"""
    global Pause_bar
    if key.decode("utf-8") == ' ':
        Pause_bar = not Pause_bar

def handle_special_keys(key, x, y):
    """Arrow keys to control speed (UP increases, DOWN decreases)."""
    global Moving_spd

    if Pause_bar:
        return

    if key == GLUT_KEY_UP:
        Moving_spd += 0.2
    elif key == GLUT_KEY_DOWN:
        Moving_spd = max(0.2, Moving_spd - 0.2)

# Initialize GLUT window and callbacks
glutInit()
glutInitDisplayMode(GLUT_DOUBLE | GLUT_RGB)
glutInitWindowSize(Win_width, Win_height)
glutCreateWindow(b"Interactive Moving Squares")

# Background color: black
glClearColor(0.0, 0.0, 0.0, 1.0)

# Set up GLUT handlers
glutDisplayFunc(display)
glutIdleFunc(idle)
glutReshapeFunc(reshape)
glutMouseFunc(handle_mouse)
glutKeyboardFunc(handle_keyboard)
glutSpecialFunc(handle_special_keys)

# Start animation loop
glutMainLoop()
