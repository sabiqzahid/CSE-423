from OpenGL.GL import *
from OpenGL.GLUT import *
from OpenGL.GLU import *
import random
import time

Win_width, Win_height = 900, 700

dic_rain_drop = {}
dic_rain__st_end2 = {}

x_Rain = 0
x_Rain2=0

BG_clr = 0.2 

def rain_st_end(C=150):
    global dic_rain_drop
    dic_rain_drop = {}
    for k in range(C):
        x = random.randint(0, Win_width)
        y = random.randint(0, Win_height)
        dic_rain_drop[f"drop_{k}"] = [x, y]
        
def rain_st_end2(C=150):
    global dic_rain__st_end2
    dic_rain__st_end2 = {}
    for m in range(C):
        x2 = random.randint(0, Win_width)
        y2 = random.randint(0, Win_height)
        dic_rain__st_end2[f"_st_end2_{m}"] = [x2, y2]

def rain_lines():
    glColor3f(0.2, 0.4, 1.0)
    glBegin(GL_LINES)
    for st_end in dic_rain_drop.values():
        glVertex2f(st_end[0], st_end[1])                       # Start point
        glVertex2f(st_end[0] + x_Rain * 3, st_end[1] - 15)     # End point
    glEnd()
    
def rain_lines2():
    glColor3f(1, 1, 1)
    glBegin(GL_LINES)
    for st_end2 in dic_rain__st_end2.values():
        glVertex2f(st_end2[0], st_end2[1])                       # Start point
        glVertex2f(st_end2[0] + x_Rain2 * 3, st_end2[1] - 3)     # End point
    glEnd()

def Change_rain_lines():
    global dic_rain_drop
    for key in dic_rain_drop:
        st_end = dic_rain_drop[key]
        st_end[0] += x_Rain
        st_end[1] -= 20 #speed of the rain
        if st_end[1] < 0:
            st_end[1] = random.randint(0, Win_height)
            st_end[0] = random.randint(0, Win_width)
    glutPostRedisplay()
    time.sleep(0.01)
    
def Change_rain_lines2():
    global dic_rain__st_end2
    for key in dic_rain__st_end2:
        st_end2 = dic_rain__st_end2[key]
        st_end2[0] += x_Rain2
        st_end2[1] -= 10 #speed of the rain
        if st_end2[1] < 0:
            st_end2[1] = random.randint(0, Win_height)
            st_end2[0] = random.randint(0, Win_width)
    glutPostRedisplay()
    time.sleep(0.02)
    
def both_changed_rains():
    Change_rain_lines()
    Change_rain_lines2()
    
def blue_prints():
       
#floor
    glBegin(GL_TRIANGLES)
    glColor3f(0.545, 0.271, 0.075)
    glVertex2d(0,350)
    glVertex2d(0,0)
    glVertex2d(900,0)
    glEnd()
    glBegin(GL_TRIANGLES)
    glColor3f(0.545, 0.271, 0.075)
    glVertex2d(0,350)
    glVertex2d(900,350)
    glVertex2d(900,0)
    
    glEnd()
    
#grasses
    glColor3f(0.678, 0.847, 0.1)
    glBegin(GL_TRIANGLES)
    gx = 0
    gy = 300
    gmy = 330

    glVertex2f(0, 300)
    glVertex2f(30, 300)
    glVertex2f(15, 330)
    
    glEnd()

    glColor3f(0.0, 1.0, 0.0)
    glBegin(GL_TRIANGLES)
    while gx < Win_width:
        glVertex2f(gx, gy)
        glVertex2f(gx + 30, gy)
        glVertex2f(gx + 15, gmy)
        gx += 30
        
    glEnd()
    
#triangle_shed
    glColor3f(0.678, 0.847, 0.902)
    glBegin(GL_TRIANGLES)
    glVertex2f(330, 400)
    glVertex2f(570, 400)
    glVertex2f(450, 500)
    
    glEnd()

#triangle_border
    glColor(0, 0, 0)
    glBegin(GL_LINES)
    glVertex2f(330, 400)
    glVertex2f(570, 400)
    glVertex2f(450, 501)
    glVertex2f(570, 400)
    glVertex2f(330, 400)
    glVertex2f(450, 501)
    
    glEnd()

#home_border
    glColor3f(0, 0, 0)
    glBegin(GL_LINES)
    glVertex2f(350, 300)
    glVertex2f(350, 400)
    glVertex2f(550, 300)
    glVertex2f(550, 400)
    glVertex2f(550, 300)
    glVertex2f(350, 300)
    glVertex2f(350, 400)
    glVertex2f(550, 400)
    
    glEnd()

#home
    glBegin(GL_TRIANGLES)
    glColor3f(0.4, 0.7, 0.85)
    glVertex2f(350, 400)
    glVertex2f(350, 300)
    glVertex2f(550, 300)
    glVertex2f(550, 300)
    glVertex2f(550, 400)
    glVertex2f(350, 400)
    
    glEnd()

#home_window
    glColor3f(0, 0, 0)
    glBegin(GL_LINES)
    glVertex2f(370, 330)
    glVertex2f(370, 370)
    glVertex2f(400, 330)
    glVertex2f(400, 370)
    glVertex2f(400, 330)
    glVertex2f(370, 330)
    glVertex2f(370, 370)
    glVertex2f(400, 370)
    
    glEnd()

#home_door
    glColor3f(0, 0, 0)
    glBegin(GL_LINES)
    glVertex2f(450, 300)
    glVertex2f(450, 370)
    glVertex2f(480, 300)
    glVertex2f(480, 370)
    glVertex2f(480, 300)
    glVertex2f(450, 300)
    glVertex2f(450, 370)
    glVertex2f(480, 370)
    
    glEnd()
   
def View_Display():
    glClearColor(BG_clr, BG_clr, BG_clr, 1)
    glClear(GL_COLOR_BUFFER_BIT)
    blue_prints()
    rain_lines2()
    rain_lines()

    glutSwapBuffers()

def day_night_keyb_listeners(key, x, y):
    global BG_clr
    if key == b'l' or key == b'L':
        if BG_clr < 0.8:
            BG_clr += 0.02
    elif key == b'd' or key == b'D':
        if BG_clr > 0.2:
            BG_clr -= 0.02
    
    glutPostRedisplay()
    
def arrow_keyb_listeners(key, x, y):
    global x_Rain
    global x_Rain2
    
    for i in range(0,3):       
            if key == GLUT_KEY_LEFT:
                x_Rain -= 0.1
                x_Rain2 -=0.1
                
            elif key == GLUT_KEY_RIGHT:
                x_Rain += 0.1
                x_Rain2 += 0.1
    glutPostRedisplay()
    

def restructure(w, h):
    glViewport(0, 0, w, h)
    glMatrixMode(GL_PROJECTION)
    glLoadIdentity()
    gluOrtho2D(0, w, 0, h)
    glMatrixMode(GL_MODELVIEW)

glutInit()
glutInitDisplayMode(GLUT_DOUBLE | GLUT_RGB)
glutInitWindowSize(Win_width, Win_height)
glutInitWindowPosition(460, 0)
glutCreateWindow(b"RAINING HOUSE")

rain_st_end2()
rain_st_end()

glutDisplayFunc(View_Display)
glutReshapeFunc(restructure)
glutSpecialFunc(arrow_keyb_listeners)
glutKeyboardFunc(day_night_keyb_listeners)
glutIdleFunc(both_changed_rains)
glutMainLoop()
