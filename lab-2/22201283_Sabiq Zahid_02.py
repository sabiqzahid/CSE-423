from OpenGL.GL import *
from OpenGL.GLUT import *
from OpenGL.GLU import *
import random
import time

Win_Width, Win_Height = 900, 600
Bar_Width = 100
Bar_Height = 20

Button_y = Win_Height - 50
Left_Button_X = 50
Mid_Button_X = Win_Width // 2
Right_Button_X = Win_Width - 50
Button_Size = 20

Diamond_Size = 20
Game_End = False
Count = 0
Stop = False
Prev_Time = time.time()

class Catcher():
    def __init__(self):
        global Bar_Height, Bar_Width, Win_Width, Win_Height
        self.catcher_x = Win_Width // 2
        self.catcher_y = Win_Height//12
        self.catcher_color = [1.0, 1.0, 1.0]
        
class Diamond():
    def __init__(self):
        global Win_Width, Win_Height
        self.diamond_x = random.randint(100, Win_Width - 100)
        self.diamond_y = float(Win_Height)
        self.diamond_acceleration = 20
        self.diamond_speed = 200
        self.diamond_color=None
        
catch=Catcher()
diamond=Diamond()

def Pixel_draw(i, y):
    glBegin(GL_POINTS)
    glVertex2i(int(i), int(y))
    glEnd()

def zone_finder(x1, y1, x2, y2):
    change_x = x2 - x1
    change_y = y2 - y1
    
    abs_change_x = abs(change_x)
    abs_change_y = abs(change_y)
    
    if abs_change_x <= abs_change_y:
        if change_x >= 0 and change_y >= 0:
            return 1
        elif change_x >= 0 and change_y < 0:
            return 6
        elif change_x < 0 and change_y >= 0:
            return 2
        else:
            return 5
    
    else:
        if change_x >= 0 and change_y >= 0:
            return 0
        elif change_x >= 0 and change_y < 0:
            return 7
        elif change_x < 0 and change_y >= 0:
            return 3
        else:
            return 4

def change_to_Z0(i, y, Zone):
    if Zone == 0:
        return i, y
    elif Zone == 1:
        return y, i
    elif Zone == 2:
        return y, -i
    elif Zone == 3:
        return -i, y
    elif Zone == 4:
        return -i, -y
    elif Zone == 5:
        return -y, -i
    elif Zone == 6:
        return -y, i
    elif Zone == 7:
        return i, -y

def back_to_actual_zone(i, y, Zone):
    if Zone == 0:
        return i, y
    elif Zone == 1:
        return y, i
    elif Zone == 2:
        return -y, i
    elif Zone == 3:
        return -i, y
    elif Zone == 4:
        return -i, -y
    elif Zone == 5:
        return -y, -i
    elif Zone == 6:
        return y, -i
    elif Zone == 7:
        return i, -y

def Line_Drawing(x1, y1, x2, y2):
    Zone = zone_finder(x1, y1, x2, y2)
    x1_Z0, y1_Z0 = change_to_Z0(x1, y1, Zone)
    x2_Z0, y2_Z0 = change_to_Z0(x2, y2, Zone)

    if x2_Z0 < x1_Z0:
        x1_Z0, x2_Z0 = x2_Z0, x1_Z0
        y1_Z0, y2_Z0 = y2_Z0, y1_Z0

    Change_x_Z0 = x2_Z0 - x1_Z0
    Change_y_Z0 = y2_Z0 - y1_Z0

    D = 2 * Change_y_Z0 - Change_x_Z0
    East = 2 * Change_y_Z0
    North_East = 2 *(Change_y_Z0 - Change_x_Z0)

    y = y1_Z0

    for i in range(x1_Z0, x2_Z0 + 1):
        OG_x, OG_y = back_to_actual_zone(i, y, Zone)
        
        Pixel_draw(OG_x, OG_y)

        if D > 0:
            y += 1
            D += North_East
            
        else:
            D += East

def Color_Generator():
    r = random.uniform(0.1, 1.0)
    g = random.uniform(0.1, 1.0)
    b = random.uniform(0.1, 1.0)
    return [r, g, b]

diamond.diamond_color = Color_Generator()

def Draw_Catcha():
    global Bar_Width,Bar_Height
    
    glColor3f(*catch.catcher_color)
    x1 = catch.catcher_x - Bar_Width // 2
    x2 = catch.catcher_x + Bar_Width // 2
    y1 = catch.catcher_y
    y2 = catch.catcher_y + Bar_Height
    
    Line_Drawing(x1, y1, x2, y1)
    Line_Drawing(x2, y1, x2, y2)
    Line_Drawing(x2, y2, x1, y2)
    Line_Drawing(x1, y2, x1, y1)

def Draw_Diamonds():
    global Diamond_Size
    glColor3f(*diamond.diamond_color)
    
    Half = Diamond_Size // 2
    Top = (diamond.diamond_x, int(diamond.diamond_y) + Half)
    Right = (diamond.diamond_x + Half, int(diamond.diamond_y))
    Bottom = (diamond.diamond_x, int(diamond.diamond_y) - Half)
    Left = (diamond.diamond_x - Half, int(diamond.diamond_y))
    
    Line_Drawing(*Top, *Right)
    Line_Drawing(*Right, *Bottom)
    Line_Drawing(*Bottom, *Left)
    Line_Drawing(*Left, *Top)

def draw_buttons():
    #Reset button
    glColor3f(0.0, 1.0, 1.0) 
    Line_Drawing(Left_Button_X - 10, Button_y, Left_Button_X + 10, Button_y + 10)
    Line_Drawing(Left_Button_X + 10, Button_y + 10, Left_Button_X + 10, Button_y - 10)
    Line_Drawing(Left_Button_X + 10, Button_y - 10, Left_Button_X - 10, Button_y)

    #Pause button
    glColor3f(1.0, 0.5, 0.0)
    if Stop==True:
        Line_Drawing(Mid_Button_X - 8, Button_y - 10, Mid_Button_X + 10, Button_y)
        Line_Drawing(Mid_Button_X + 10, Button_y, Mid_Button_X - 8, Button_y + 10)
        Line_Drawing(Mid_Button_X - 8, Button_y + 10, Mid_Button_X - 8, Button_y - 10)
    else:
        Line_Drawing(Mid_Button_X - 5, Button_y + 10, Mid_Button_X - 5, Button_y - 10)
        Line_Drawing(Mid_Button_X + 5, Button_y + 10, Mid_Button_X + 5, Button_y - 10)

    #Exit button
    glColor3f(1.0, 0.0, 0.0)
    Line_Drawing(Right_Button_X - 10, Button_y - 10, Right_Button_X + 10, Button_y + 10)
    Line_Drawing(Right_Button_X + 10, Button_y - 10, Right_Button_X - 10, Button_y + 10)

def Collision_Handler():
    global Bar_Width, Diamond_Size

    # Catcher boundaries
    catcher_left = catch.catcher_x - Bar_Width // 2
    catcher_right = catch.catcher_x + Bar_Width // 2
    catcher_top = catch.catcher_y + Bar_Height
    catcher_bottom = catch.catcher_y

    # Diamond boundaries
    diamond_left = diamond.diamond_x - Diamond_Size // 2
    diamond_right = diamond.diamond_x + Diamond_Size // 2
    diamond_top = diamond.diamond_y + Diamond_Size // 2
    diamond_bottom = diamond.diamond_y - Diamond_Size // 2

    # AABB collision handler
    if (catcher_left < diamond_right and
        catcher_right > diamond_left and
        catcher_bottom < diamond_top and
        catcher_top > diamond_bottom):
        return True
    else:
        return False

def Show_Display():
    glClear(GL_COLOR_BUFFER_BIT)
    Draw_Catcha()
    if Game_End==False:
        Draw_Diamonds()
    draw_buttons()
    glutSwapBuffers()

def Update_Changes(changes):
    global Count, Game_End
    if Stop or Game_End:
        return
    diamond.diamond_y -= diamond.diamond_speed * changes

    if Collision_Handler() ==True:
        Count += 1
        diamond.diamond_speed += diamond.diamond_acceleration
        print("Score is:", Count)
        Reset_Diamonds()
        
    elif diamond.diamond_y < 0:
        print("Game Over! Final Score is:", Count)
        catch.catcher_color[:] = [1.0, 0.0, 0.0]
        Game_End = True

def idle():
    global Prev_Time
    Curr_Time = time.time()
    changes = Curr_Time - Prev_Time
    Prev_Time = Curr_Time
    Update_Changes(changes)
    glutPostRedisplay()

def Reset_Diamonds():
    global Win_Height
    diamond.diamond_x = random.randint(100, Win_Width - 100)
    diamond.diamond_y = Win_Height
    diamond.diamond_color = Color_Generator()

def Key_Handlers(key, i, y):
    if Stop==True or Game_End==True:
        return
    if key == GLUT_KEY_LEFT:
        catch.catcher_x = max(catch.catcher_x - 30, Bar_Width // 2)
        
    elif key == GLUT_KEY_RIGHT:
        catch.catcher_x = min(catch.catcher_x + 30, Win_Width - Bar_Width // 2)

def Keyb_Handlers(key, i, y):
    global Stop
    key = key.decode('utf-8').lower()
    
    if key == 'r':
        Game_Restart()
    elif key == ' ':
        Stop = not Stop
    elif key == 'c':
        print(f"Goodbye. Final Score: {Count}")
        glutLeaveMainLoop()

def Mouse_Handler(button, state, i, y):
    global Stop, Game_End
    if state != GLUT_DOWN:
        return
    y = Win_Height - y
    if abs(i - Left_Button_X) <= 15 and abs(y - Button_y) <= 15:
        Game_Restart()
        
    elif abs(i - Mid_Button_X) <= 15 and abs(y - Button_y) <= 15:
        Stop = not Stop
        
    elif abs(i - Right_Button_X) <= 15 and abs(y - Button_y) <= 15:
        print(f"Goodbye. Final Score is: {Count}")
        glutLeaveMainLoop()

def Game_Restart():
    global Stop, Game_End, Count
    catch.catcher_x = Win_Width // 2
    diamond.diamond_x = random.randint(100, Win_Width - 100)
    diamond.diamond_y = Win_Height
    diamond.diamond_color = Color_Generator()
    catch.catcher_color = [1.0, 1.0, 1.0]
    Stop = False
    Game_End = False
    Count = 0
    diamond.diamond_speed = 200
    glutPostRedisplay()

glutInit()
glutInitDisplayMode(GLUT_DOUBLE | GLUT_RGB)
glutInitWindowSize(Win_Width, Win_Height)

glutCreateWindow(b"Diamond Catcher Game")
glClearColor(0.0, 0.0, 0.0, 1.0)
gluOrtho2D(0, Win_Width, 0, Win_Height)
glPointSize(2)

glutDisplayFunc(Show_Display)
glutIdleFunc(idle)
glutSpecialFunc(Key_Handlers)
glutKeyboardFunc(Keyb_Handlers)
glutMouseFunc(Mouse_Handler)

glutMainLoop()
