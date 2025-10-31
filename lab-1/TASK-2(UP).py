from OpenGL.GL import *
from OpenGL.GLUT import *
from OpenGL.GLU import *
import time
import random

Win_width, Win_height = 900, 700

Sqr_points_dic = {}
Sqr_point_unque_id = 0

Moving_spd = 5

Flickering_sqr_points = False
Pause_bar = False

Flickering_state = True 
prev_flickering_time = time.time()

class Point:
    def __init__(self, x, y):
        self.x = x
        self.y = y
        self.diagonal_x = random.choice([-1, 1])   #diagonal movement x horizontally
        self.diagonal_y = random.choice([-1, 1])    #diagonal movement y
        self.present = True
        self.color = [random.random(), random.random(), random.random()] #random color generating

def making_Sqr_points(points):
    if not points.present: 
        return
    half_sqr = 6
    glColor3f(*points.color) #random color taken
    glBegin(GL_TRIANGLES)

    # First triangle
    glVertex2f(points.x - half_sqr, points.y - half_sqr)  
    glVertex2f(points.x + half_sqr, points.y - half_sqr)  
    glVertex2f(points.x + half_sqr, points.y + half_sqr)  

    # Second triangle
    glVertex2f(points.x + half_sqr, points.y + half_sqr)  
    glVertex2f(points.x - half_sqr, points.y + half_sqr)  
    glVertex2f(points.x - half_sqr, points.y - half_sqr)  

    glEnd()

def change_of_all_points():
    global Flickering_state
    global prev_flickering_time
    
    if Flickering_sqr_points ==True:
        if time.time() - prev_flickering_time > 0.1: #current time - prev time
            Flickering_state = not Flickering_state #blinking off/on
            prev_flickering_time = time.time() #updating new time

    if Pause_bar:
        return
    
    for points in Sqr_points_dic.values():
        if Flickering_sqr_points ==True:
            points.present=Flickering_state
        else:
            points.present=True
        
        points.x += points.diagonal_x* Moving_spd
        points.y += points.diagonal_y* Moving_spd

        if points.x <= 0 or points.x >= Win_width:
            points.diagonal_x*= -1

        if points.y <= 0 or points.y >= Win_height:
            points.diagonal_y*= -1

def View_Display():
    glClear(GL_COLOR_BUFFER_BIT)
    for points in Sqr_points_dic.values():
        making_Sqr_points(points)
    glutSwapBuffers()

def idle():
    change_of_all_points()
    glutPostRedisplay()

def restructure(w, h):
    global Win_width
    global Win_height
    Win_width, Win_height = w, h

    glViewport(0, 0, w, h)
    glMatrixMode(GL_PROJECTION)
    glLoadIdentity()
    gluOrtho2D(0, w, 0, h)
    glMatrixMode(GL_MODELVIEW)
    glLoadIdentity()

def keyboard_lisner_function(key, x, y):
    global Pause_bar
    
    if key.decode("utf-8") == " ":
        Pause_bar = not Pause_bar

def arrow_keyb_listeners(key, x, y):
    global Moving_spd

    if Pause_bar:
        return
    
    if key == GLUT_KEY_UP:
        Moving_spd += 0.5
    elif key == GLUT_KEY_DOWN:
        Moving_spd = max(0.5, Moving_spd - 0.5)
        
def mouse_lisner_function(btn, state, x, y):
    global Flickering_sqr_points
    global Sqr_point_unque_id
    y = Win_height - y

    if state!= GLUT_DOWN:
        return
    if btn == GLUT_RIGHT_BUTTON:
        Sqr_points_dic[Sqr_point_unque_id] = Point(x, y)
        Sqr_point_unque_id += 1 #acts as key
    elif btn == GLUT_LEFT_BUTTON:
        Flickering_sqr_points = not Flickering_sqr_points

glutInit()
glutInitWindowPosition(460, 0)
glutInitDisplayMode(GLUT_DOUBLE | GLUT_RGB)
glutInitWindowSize(Win_width, Win_height)
glutCreateWindow(b"MOVING OF POINTS")
glClearColor(0.0, 0.0, 0.0, 1.0)
glutDisplayFunc(View_Display)
glutIdleFunc(idle)
glutReshapeFunc(restructure)
glutMouseFunc(mouse_lisner_function)
glutKeyboardFunc(keyboard_lisner_function)
glutSpecialFunc(arrow_keyb_listeners)
glutMainLoop()
