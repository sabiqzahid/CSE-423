from OpenGL.GL import *
from OpenGL.GLUT import *
from OpenGL.GLU import *
import random
import time

Win_width, Win_height = 900, 700

# Raindrop structure
R_drops = {} #rd={}
x_Rain = 0.0
BG_clr = 0.0  # 0 = night, 1 = day


def triangle_shed():
    glColor3f(0.5, 0.0, 0.7)
    glBegin(GL_TRIANGLES)
    glVertex2f(330,400) 
    glVertex2f(570,400)
    glVertex2f(450,500)
    
    glEnd()
    
def Tri_b():
    glColor(0,0,0)
    glBegin(GL_LINES)
    glVertex2f(330,400) 
    glVertex2f(570,400)
    glVertex2f(450,500)
    
    glEnd()   

def box_b():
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
    
def box():
    glBegin(GL_TRIANGLES)
    glColor3f(1,0,1)
    glVertex2f(350,400)
    glVertex2f(350,300)
    glVertex2f(550,300)
    glVertex2f(550,300)
    glVertex2f(550,400)
    glVertex2f(350,400)
     
    glEnd()
    
def window():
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
    
def door():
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
    
def grass():
    glColor(0,1,0)
    glBegin(GL_TRIANGLES)
    
    gx=0
    gy=300
    gmy=330
    
    glVertex2f(0, 300)
    glVertex2f(30, 300)
    glVertex2f(15, 330)
    
    glEnd()
    
    glColor(0,1,0)
    glBegin(GL_TRIANGLES)
    for i in range(1, Win_width-1):
        gx+=30
        glVertex2f(gx, gy)
        glVertex2f(gx+30, gy)
        glVertex2f(gx+15, gmy)
    
    glEnd()

def rainDrop(C=300):
    global R_drops
    R_drops = {}
    for k in range(C):
        x = random.randint(0, Win_width)
        y = random.randint(0, Win_height)
        R_drops[f"drop_{k}"] = [x, y]  # Using a dictionary instead of a list

def rain_lines():
    glColor3f(0.2, 0.4, 1.0)
    glBegin(GL_LINES)
    for drop in R_drops.values():
        glVertex2f(drop[0], drop[1])                       # Start point
        glVertex2f(drop[0] + x_Rain * 3, drop[1] - 15)     # End point
    glEnd()

def updateRain():
    global R_drops
    for key in R_drops:
        drop = R_drops[key]
        drop[0] += x_Rain
        drop[1] -= 10
        if drop[1] < 0:
            drop[1] = random.randint(0, Win_height)
            drop[0] = random.randint(0, Win_width)
    glutPostRedisplay()
    time.sleep(0.01)

def display():
    glClearColor(BG_clr, BG_clr, BG_clr, 1.0)
    glClear(GL_COLOR_BUFFER_BIT)
    rain_lines()
    grass()
    triangle_shed()
    Tri_b()
    box()
    box_b()
    window()
    door()
    
    glutSwapBuffers()

def rainfall_animation(value=0):
    updateRain()
    glutTimerFunc(10, rainfall_animation, 0) #timer callback

def specialKeys(key, x, y):
    global x_Rain
    if key == GLUT_KEY_LEFT:
        x_Rain -= 0.1
    elif key == GLUT_KEY_RIGHT:
        x_Rain += 0.1
    glutPostRedisplay() 

def keyboard(key, x, y):
    global BG_clr
    if key == b'd' or key==b'D':  # night to day
        if BG_clr < 1.0:
            BG_clr += 0.02
    elif key == b'n' or key==b'N':  # day to night
        if BG_clr > 0.0:
            BG_clr -= 0.02

    glutPostRedisplay()
    

def reshape(w, h):
    glViewport(0, 0, w, h)
    glMatrixMode(GL_PROJECTION)
    glLoadIdentity()
    gluOrtho2D(0, w, 0, h)
    glMatrixMode(GL_MODELVIEW)


glutInit()
glutInitDisplayMode(GLUT_DOUBLE | GLUT_RGB)
glutInitWindowSize(Win_width, Win_height)
glutInitWindowPosition(460, 0)
glutCreateWindow(b"house and rain")
rainDrop()
glutDisplayFunc(display)
glutReshapeFunc(reshape)
glutSpecialFunc(specialKeys)
glutKeyboardFunc(keyboard)
rainfall_animation()
glutMainLoop()


