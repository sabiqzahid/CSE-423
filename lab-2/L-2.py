from OpenGL.GL import *
from OpenGL.GLUT import *
from OpenGL.GLU import *
import sys
import math
import random
import time

W_Width, W_Height = 800,800
score=0
pause=False
speed=0.5
game_over=False

time_0 = time.time()

class catcher:
   def __init__(self):
      self.l_x,self.l_y=0,20
      self.r_x,self.r_y=130,20
      self.move=15

class hira:
   def __init__(self):
      self.r,self.g,self.b=random.randint(20, 255)/255, random.randint(20, 255)/255, random.randint(20, 255)/255
      self.x,self.y=random.randint(10,490),700
      self.radius=10

bat=catcher()
diamond=hira()

def draw():
   global bat,diamond,game_over
   glColor3f(255/255, 0/255, 0/255)
   line(0,700,500,700)
   #Left Arrow-Restart
   glColor3f(0.0, 0.9, 1.0)
   line(20,745,75,745) 
   line(20,745,45,720) 
   line(20,745,45,770)
   #Double Line-Pause
   glColor3f(1.0, 0.85, 0.1)
   line(230,770,230,720)
   line(270,770,270,720)
   #Cross-Quit
   glColor3f(1.0, 0, 0)
   line(420,720,470,770)
   line(420,770,470,720)
   #catcher
   if game_over:
      glColor3f(1, 0, 0)
   else:
      glColor3f(1.0, 1.0, 1.0)
   line(bat.l_x,bat.l_y,bat.r_x,bat.r_y)
   line(bat.r_x-20,bat.r_y-20,bat.l_x+20,bat.l_y-20)
   line(bat.l_x+20,bat.l_y-20,bat.l_x,bat.l_y)
   line(bat.r_x-20,bat.r_y-20,bat.r_x,bat.r_y)
   #diamond
   if not game_over:
      glColor3f(diamond.r,diamond.g,diamond.b)
      line(diamond.x-diamond.radius,diamond.y-diamond.radius,diamond.x,diamond.y)
      line(diamond.x,diamond.y,diamond.x+diamond.radius,diamond.y-diamond.radius)
      line(diamond.x,diamond.y-2*diamond.radius,diamond.x-diamond.radius,diamond.y-diamond.radius)
      line(diamond.x,diamond.y-2*diamond.radius,diamond.x+diamond.radius,diamond.y-diamond.radius)

def animate():
    global diamond,score,bat,pause,game_over,time_0,delta,speed
    if not game_over:
      time_1 = time.time()
      delta=time_1-time_0

      if diamond.y<=0:
        game_over=True
        print(f'Game Over!\n Fianl Score:{score}')
      elif diamond.y-diamond.radius*2<=bat.l_y<=diamond.y-diamond.radius and bat.l_x<=diamond.x<=bat.r_x:
        score+=1
        print(f'Score: {score}')
        time_1 = time.time()
        delta=time_1-time_0
        diamond.r,diamond.g,diamond.b=random.randint(20,255)/255, random.randint(20, 255)/255, random.randint(20, 255)/255
        diamond.x,diamond.y=random.randint(10,490),700
      elif not pause:
        diamond.y-=speed+delta*0.1
    
    glutPostRedisplay()

def draw_pixel(x, y):
    glBegin(GL_POINTS)
    glVertex2i(int(x),int(y))
    glEnd()

def line(x_1, y_1, x_2, y_2):
    dx=x_2-x_1
    dy=y_2-y_1
    if abs(dx) > abs(dy):
        if dx >= 0 and dy >= 0: 
           zone= 0
        if dx < 0 and dy >= 0: 
           zone= 3
        if dx < 0 and dy < 0: 
           zone= 4
        if dx >= 0 and dy < 0: 
           zone= 7
    else:
        if dx >= 0 and dy >= 0: 
           zone= 1
        if dx < 0 and dy >= 0: 
           zone= 2
        if dx < 0 and dy < 0: 
           zone= 5
        if dx >= 0 and dy < 0: 
           zone= 6

    if zone == 0: 
      xp_1=x_1
      yp_1=y_1
      xp_2=x_2
      yp_2=y_2
    elif zone == 1: 
      xp_1=y_1
      yp_1=x_1
      xp_2=y_2
      yp_2=x_2
    elif zone == 2:
      xp_1=y_1
      yp_1=-x_1
      xp_2=y_2
      yp_2=-x_2
    elif zone == 3: 
      xp_1=-x_1
      yp_1=y_1
      xp_2=-x_2
      yp_2=y_2
    elif zone == 4: 
      xp_1=-x_1
      yp_1=-y_1
      xp_2=-x_2
      yp_2=-y_2
    elif zone == 5: 
      xp_1=-y_1
      yp_1=-x_1
      xp_2=-y_2
      yp_2=-x_2
    elif zone == 6:  
      xp_1=-y_1
      yp_1=x_1
      xp_2=-y_2
      yp_2=x_2
    elif zone == 7: 
      xp_1=x_1
      yp_1=-y_1
      xp_2=x_2
      yp_2=-y_2

    dx=xp_2-xp_1
    dy=yp_2-yp_1
    d=(2*dy)-dx
    dNE=2*(dy-dx)
    dE=2*dy

    while xp_1<=xp_2:
      if zone == 0: 
        draw_pixel(xp_1,yp_1)
      elif zone == 1: 
        draw_pixel(yp_1,xp_1)
      elif zone == 2: 
        draw_pixel(-yp_1,xp_1)
      elif zone == 3: 
        draw_pixel(-xp_1,yp_1)
      elif zone == 4: 
        draw_pixel(-xp_1,-yp_1)
      elif zone == 5: 
        draw_pixel(-xp_1,-yp_1)
      elif zone == 6:
        draw_pixel(yp_1,-xp_1)
      elif zone == 7:
        draw_pixel(xp_1,-yp_1)
      if d>0:
        d+=dNE
        xp_1+=1
        yp_1+=1
      else:
        d+=dE
        xp_1+=1

def mouseListener(button, state, x, y):
    global score,pause,game_over,diamond,speed,score,time_0
    if button==GLUT_LEFT_BUTTON and state == GLUT_DOWN: 
      if 20<=x<=75 and 720<=W_Height-y<=770:
            print("Starting over")
            diamond.r,diamond.g,diamond.b=random.randint(20,255)/255, random.randint(20, 255)/255, random.randint(20, 255)/255
            diamond.x,diamond.y=random.randint(10,490),700
            speed=0.5
            score=0
            pause=False
            game_over=False
            time_0=time.time()
      if not game_over:
        if 230<=x<=270 and 720<=W_Height-y<=770:
           print('pause')
           pause= not pause
      if 420<=x<=470 and 720<=W_Height-y<=770:
            print(f"Final Score: {score}\n--------------\nGoodbye!")
            glutDestroyWindow(glutGetWindow()) 
            sys.exit()
    glutPostRedisplay()

def special_keyboard_listener(key, x, y):
  global bat
  if not pause and not game_over:
    if key == GLUT_KEY_RIGHT:
      if bat.r_x<W_Width:
        bat.r_x+=bat.move
        bat.l_x+=bat.move
        if bat.r_x>W_Width:
          extra=bat.r_x-W_Width
          bat.r_x-=extra
          bat.l_x-=extra
    elif key == GLUT_KEY_LEFT:
      if bat.l_x>0:
        bat.r_x-=bat.move
        bat.l_x-=bat.move 
        if bat.l_x<0:
          bat.r_x-=bat.l_x
          bat.l_x-=bat.l_x
  glutPostRedisplay()

def display():
    glClear(GL_COLOR_BUFFER_BIT | GL_DEPTH_BUFFER_BIT)
    glClearColor(0,0,0,0);
    glClear(GL_COLOR_BUFFER_BIT | GL_DEPTH_BUFFER_BIT)
    glMatrixMode(GL_MODELVIEW)
    glLoadIdentity()
    gluLookAt(0,0,200,	0,0,0,	0,1,0)
    glMatrixMode(GL_MODELVIEW)
    iterate()
    draw()
    animate()
    glutSwapBuffers()
    
def iterate():
    glViewport(0, 0, W_Width, W_Height )
    glMatrixMode(GL_PROJECTION)
    glLoadIdentity()
    glOrtho(0.0, W_Width, 0.0, W_Height , 0.0, 1.0)
    glMatrixMode (GL_MODELVIEW)
    glLoadIdentity()

def init():
    glClearColor(0,0,0,0)
    glMatrixMode(GL_PROJECTION)
    glLoadIdentity()
    gluPerspective(104,	1,	1,	1000.0)

glutInit()
glutInitWindowSize(W_Width, W_Height)
glutInitWindowPosition(500, 0)
glutInitDisplayMode(GLUT_DEPTH | GLUT_DOUBLE | GLUT_RGB)

glutCreateWindow(b"Diamond Catch")
init()
glutDisplayFunc(display)

glutSpecialFunc(special_keyboard_listener)
glutMouseFunc(mouseListener)
glutMainLoop()


