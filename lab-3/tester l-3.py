from OpenGL.GL import *
from OpenGL.GLUT import *
from OpenGL.GLU import *
from OpenGL.GLUT import GLUT_BITMAP_HELVETICA_18
import math
import random


Win_Width, Win_Height, Grid_Shape = 1000, 800, 900
fovY = 120


class Player_class:
    def __init__(self):
        self.position_plyr = [0, 0, 0]
        self.angle_plyr = 0
        self.turn_plyr = 10
        self.life_stat_plyr = 5
        self.score_plyr = 0
        self.spd_plyr = 20
        
class Enemy_class:
    def __init__(self):
        self.enemy_list = []
        self.enemy_speed = 0.1
        self.enemy_count = 5
        self.enemy_size = 60
        self.enemy_time = 0
        
class EnemyPulse:
    def __init__(self):
        self.pulse = 1.0
        self.pulse_time = 0

class Gun_class:
    def __init__(self):
        self.gun_point = [35, 15, 75]
        self.gun_bullet_size = 10
        self.bullet_spd = 10
        self.spd_gun = 5

class Bullet_Handle_class:
    def __init__(self):
        self.bullet_lis = []
        self.missed_bullets = 0
        self.miss_bullet_limit = 10
        
class Camera_class:
    def __init__(self):
        self.position_cam = [0, 400, 400]
        self.radius_cam = 400
        self.height_cam = 400
        self.angle_cam = 0

class CheatMode:
    def __init__(self):
        self.cheat_angle_margin = 0.1
        self.cheat_angle_margin_fpp = self.cheat_angle_margin / 2
        
class Modes:
    def __init__(self):
        self.fpp = False
        self.end = False
        self.cheat = False
        self.cheat_vision = False

class Game:
    def __init__(self):
        
        self.Player_class = Player_class()
        self.enemies = Enemy_class()
        self.enemypulse = EnemyPulse()
        
        self.gun = Gun_class()
        self.bullets = Bullet_Handle_class()
        
        
        self.Camera_class = Camera_class()
        self.cheatmode = CheatMode()
        self.modes = Modes()

play = Game()

def Player_Drawing():
    glPushMatrix()
    glTranslatef(*play.Player_class.position_plyr)
    glRotatef(play.Player_class.angle_plyr, 0, 0, 1)
    
    if play.modes.end:
        glRotatef(-90, 1, 0, 0)

    leg_gap = 35
    body_height = 45
    leg_height = 55
    
    # Draw legs
    leg_position_lis = [0, leg_gap]
    glColor3f(0.0, 0.0, 1.0)
    
    for posi in leg_position_lis:
        glPushMatrix()
        glTranslatef(posi, 0, 0)
        gluCylinder(gluNewQuadric(), 5, 10, leg_height, 10, 10)
        glPopMatrix()

    # Draw body
    glTranslatef(leg_gap / 2, 0, leg_height + 20)
    glColor3f(0.329, 0.419, 0.188)
    glutSolidCube(body_height)

    # Draw head
    glPushMatrix()
    glTranslatef(0, 0, body_height)
    glColor3f(0.0, 0.0, 0.0)
    gluSphere(gluNewQuadric(), 20, 10, 10)
    glPopMatrix()

    # Draw arms
    arm_position_lis = [body_height / 2, -body_height / 2]
    glColor3f(1.0, 0.87, 0.74)
    
    for posi in arm_position_lis:
        glPushMatrix()
        glTranslatef(posi, -60, 10)
        glRotatef(-90, 1, 0, 0)
        gluCylinder(gluNewQuadric(), 4, 8, 50, 10, 10)
        glPopMatrix()

    # Draw gun
    glPushMatrix()
    glTranslatef(0, -100, 10)
    glRotatef(-90, 1, 0, 0)
    glColor3f(0.75, 0.72, 0.75)
    gluCylinder(gluNewQuadric(), 1, 10, 80, 10, 10)
    glPopMatrix()

    glPopMatrix()
    
def Enemy_Drawing(x, y, z):
    global play
    glPushMatrix()
    glTranslatef(x, y, z + 45)  # Base + body center
    glScalef(play.enemypulse.pulse, play.enemypulse.pulse, play.enemypulse.pulse)
    # Red lower body
    glColor3f(1, 0, 0)
    gluSphere(gluNewQuadric(), 35, 10, 10)
    # Black upper head
    glTranslatef(0, 0, 50)
    glColor3f(0, 0, 0)
    gluSphere(gluNewQuadric(), 15, 10, 10)
    glPopMatrix()
    
def Rebirth_Enemy():
    global play
    if play.modes.end==True:
        return

    while len(play.enemies.enemy_list) < play.enemies.enemy_count:
        x = random.uniform(-Grid_Shape + 100, Grid_Shape - 100)
        y = random.uniform(-Grid_Shape + 100, Grid_Shape - 100)

        # Ensure enemy is not too close to player
        dx = play.Player_class.position_plyr[0] - x
        dy = play.Player_class.position_plyr[1] - y
        if math.hypot(dx, dy) > 200:
            play.enemies.enemy_list.append([x, y, 0])  # z = 0

        
def Enemy_Movements():
    global play

    i = 0
    while i < len(play.enemies.enemy_list):
        enemy = play.enemies.enemy_list[i]
        plyr_x, plyr_y = play.Player_class.position_plyr[0], play.Player_class.position_plyr[1]
        enemy_x, enemy_y = enemy[0], enemy[1]

        dx = plyr_x - enemy_x
        dy = plyr_y - enemy_y
        distance = math.hypot(dx, dy)

        if distance < 60:
            play.Player_class.life_stat_plyr -= 1
            print(f"Enemy touched Player! Life remaining: {play.Player_class.life_stat_plyr}")
            
            play.enemies.enemy_list.pop(i)  # remove enemy safely
            Rebirth_Enemy()

            if play.Player_class.life_stat_plyr <= 0:
                print(f'Your Final Score {play.Player_class.score_plyr}')
                play.bullets.bullet_lis = []
                play.enemies.enemy_list = []
                play.modes.end = True
                play.modes.cheat = False
            # do not increment i, since list shifted left after removal
            continue

        # Move toward Player
        angle_rads = math.atan2(dy, dx)
        enemy[0] += play.enemies.enemy_speed * math.cos(angle_rads)
        enemy[1] += play.enemies.enemy_speed * math.sin(angle_rads)

        i += 1  # only increment if no removal



def Hitting_Enemy():
    global play

    i = 0
    while i < len(play.bullets.bullet_lis):
        bullet = play.bullets.bullet_lis[i]
        bx, by = bullet[0], bullet[1]

        j = 0
        while j < len(play.enemies.enemy_list):
            enemy = play.enemies.enemy_list[j]
            enemy_x, enemy_y = enemy[0], enemy[1]
            distsnce = math.hypot(bx - enemy_x, by - enemy_y)

            if distsnce <= play.enemies.enemy_size:
                play.Player_class.score_plyr += 1
                play.bullets.bullet_lis.pop(i)  # remove bullet
                play.enemies.enemy_list.pop(j)  # remove enemy
                Rebirth_Enemy()
                # Since bullet is removed, do not increment i
                break
            else:
                j += 1  # only increment j if no removal

        else:
            # Only increment i if bullet was not removed
            i += 1
            
            
def Enemy_Spd_Update(value=0):
    """Gradually increase enemy speed end time."""
    global play

    # Update speed based on elapsed time
    time_factor = play.enemies.enemy_time / 60
    play.enemies.enemy_speed = 0.07 + 5 * time_factor

    # Increment time counter slightly
    play.enemies.enemy_time += 0.5

    # Schedule the next update after 1 second (1000 ms)
    glutTimerFunc(1000, Enemy_Spd_Update, 0)

def Enemy_Pulse():
    play.enemypulse.pulse_time += 0.01
    play.enemypulse.pulse = 1.0 + 0.5 * math.sin(play.enemypulse.pulse_time)

 
def Tiles_Walls():
    global Grid_Shape

    size_of_tile=100
    floor_limit=Grid_Shape+10

    X_Values = range(-Grid_Shape, floor_limit, size_of_tile)
    Y_Values = range(-Grid_Shape, floor_limit, size_of_tile)

    glBegin(GL_QUADS)
    for x in X_Values:
        for y in Y_Values:
            #Checkerboard pattern
            if (x + y) % (size_of_tile*2)==0:
                glColor3f(1.0, 1.0, 1.0)
                
            else:
                glColor3f(0.7, 0.6, 0.9)

            # Draw individual quad on the floor
            glVertex3f(x, y, 0)
            glVertex3f(x + size_of_tile, y, 0)
            glVertex3f(x + size_of_tile, y + size_of_tile, 0)
            glVertex3f(x, y + size_of_tile, 0)
            
    glEnd()
    Colored_Walls(size_of_tile, floor_limit) 

def Colored_Walls(size_of_tile, floor_limit):
    global Grid_Shape

    right_wall_x = Grid_Shape + size_of_tile
    glBegin(GL_QUADS)
    
    # Green Left Wall
    glColor3f(0.0, 1.0, 0.0)
    glVertex3f(-Grid_Shape, -Grid_Shape, 0)
    glVertex3f(-Grid_Shape, Grid_Shape + size_of_tile, 0)
    glVertex3f(-Grid_Shape, Grid_Shape + size_of_tile, 100)
    glVertex3f(-Grid_Shape, -Grid_Shape, 100)

    # Blue Right Wall
    glColor3f(0.0, 0.0, 1.0)
    glVertex3f(right_wall_x, -Grid_Shape, 0)
    glVertex3f(right_wall_x, Grid_Shape + size_of_tile, 0)
    glVertex3f(right_wall_x, Grid_Shape + size_of_tile, 100)
    glVertex3f(right_wall_x, -Grid_Shape, 100)

    # White Back Wall
    glColor3f(1.0, 1.0, 1.0)
    glVertex3f(-Grid_Shape, Grid_Shape + size_of_tile, 0)
    glVertex3f(right_wall_x, Grid_Shape + size_of_tile, 0)
    glVertex3f(right_wall_x, Grid_Shape + size_of_tile, 100)
    glVertex3f(-Grid_Shape, Grid_Shape + size_of_tile, 100)

    # Cyan Front Wall
    glColor3f(0.0, 1.0, 1.0)
    glVertex3f(-Grid_Shape, -Grid_Shape, 0)
    glVertex3f(right_wall_x, -Grid_Shape, 0)
    glVertex3f(right_wall_x, -Grid_Shape, 100)
    glVertex3f(-Grid_Shape, -Grid_Shape, 100)
    glEnd()

def Text_Drawing(x, y, text, font=GLUT_BITMAP_HELVETICA_18):
    glColor3f(1,1,1)
    glMatrixMode(GL_PROJECTION)
    glPushMatrix()
    glLoadIdentity()
    
    # Set up an orthographic projection that matches window coordinates
    gluOrtho2D(0, 1000, 0, 800)  # left, right, bottom, top
    
    glMatrixMode(GL_MODELVIEW)
    glPushMatrix()
    glLoadIdentity()
    
    # Draw text at (x, y) in screen coordinates
    glRasterPos2f(x, y)
    for chars in text:
        glutBitmapCharacter(font, ord(chars))
    
    # Restore original projection and modelview matrices
    glPopMatrix()
    glMatrixMode(GL_PROJECTION)
    glPopMatrix()
    glMatrixMode(GL_MODELVIEW)

def Firing_Bullets():
    global play
    if play.modes.end:
        return

    # Player_class and gun positions
    plyr_x, plyr_y, plyr_z = play.Player_class.position_plyr
    gun_x, gun_y, gun_z = play.gun.gun_point

    # Angle in radians
    angle_in_rads = math.radians(play.Player_class.angle_plyr + 45)  # 90 / 2 = 45

    # Calculate bullet spawn coordinates
    bullet_x = plyr_x + gun_x * math.sin(angle_in_rads) - gun_y * math.cos(angle_in_rads)
    bullet_y = plyr_y - gun_x * math.cos(angle_in_rads) - gun_y * math.sin(angle_in_rads)
    bullet_z = plyr_z + gun_z

    # Add bullet to list
    play.bullets.bullet_lis.append([bullet_x, bullet_y, bullet_z, play.Player_class.angle_plyr])

def Bullets_Movements():
    global play

    to_remove = []
    for bullet in play.bullets.bullet_lis:
        angle_rads = math.radians(bullet[3] - 90)

        # Move bullet forward
        bullet[0] += play.gun.bullet_spd * math.cos(angle_rads)
        bullet[1] += play.gun.bullet_spd * math.sin(angle_rads)

        # Check out of bounds
        if (bullet[0] > Grid_Shape + 100 or bullet[0] < -Grid_Shape or
            bullet[1] > Grid_Shape + 100 or bullet[1] < -Grid_Shape):
            to_remove.append(bullet)
            play.bullets.missed_bullets += 1
            print(f"Bullet missed! Total misses: {play.bullets.missed_bullets}")

    # Remove bullets that went out of bounds
    for b in to_remove:
        play.bullets.bullet_lis.remove(b)

    # Check game over condition
    if play.bullets.missed_bullets >= play.bullets.miss_bullet_limit:
        print(f'Your Final Score {play.Player_class.score_plyr}')
        play.modes.end = True
        play.modes.cheat = False
        play.enemies.enemy_list.clear()
        play.bullets.bullet_lis.clear()


def Bullet_Drawing(x, y, z):
    global play
    glPushMatrix()
    glTranslatef(x, y, z)
    glRotatef(-90, 1, 0, 0)
    glColor3f(1, 0, 0)
    glutSolidCube(play.gun.gun_bullet_size)
    glPopMatrix()
    

def Cheat_Mode():
    global play
    # Step 1: Get angles to all enemies
    for i in play.enemies.enemy_list:
        d_x = play.Player_class.position_plyr[0]-i[0]
        d_y = play.Player_class.position_plyr[1]-i[1]
        angle_to_enemy = math.degrees(math.atan2(d_y, d_x)) - 90
        angle_to_enemy = (angle_to_enemy + 360) % 360
        angle_diff = abs((play.Player_class.angle_plyr - angle_to_enemy + 540) % 360 - 180)

        # Step 2: Auto-fire based on tolerance
        if play.modes.fpp ==False:
            
            if angle_diff <= play.cheatmode.cheat_angle_margin:
                Firing_Bullets()
                break
        else:
            if angle_diff <= play.cheatmode.cheat_angle_margin_fpp:
                Firing_Bullets()
                break

    # Step 3: Slight rotation toward enemy for visual effect
    play.Player_class.angle_plyr = (play.Player_class.angle_plyr + play.Player_class.turn_plyr / 50) % 360
    
def Show_Display_Part():
    glClear(GL_COLOR_BUFFER_BIT | GL_DEPTH_BUFFER_BIT)
    glLoadIdentity()
    glViewport(0, 0, Win_Width, Win_Height)

    Camera_setup_part()
    Tiles_Walls()

    Player_Drawing()
    for bullet in play.bullets.bullet_lis:
        Bullet_Drawing(*bullet[:3])
        
    for enemy in play.enemies.enemy_list:
        Enemy_Drawing(*enemy)
        
    if play.modes.cheat==True:
        Cheat_Mode()
        Text_Drawing(5, 600, "[CHEAT MODE ON]")
        
    Text_Drawing(5, 690, f"Lives: {play.Player_class.life_stat_plyr}")
    Text_Drawing(5, 630, f"Missed Bullets: {play.bullets.missed_bullets}")
    Text_Drawing(5, 660, f"Score: {play.Player_class.score_plyr}")

    glutSwapBuffers()

def MouseHandler(button, state, x, y):
    global play
    if play.modes.end or state != GLUT_DOWN:
        return
    
    if button == GLUT_RIGHT_BUTTON:
        play.modes.fpp = not play.modes.fpp
        play.modes.cheat_vision = False

    else:
        if button == GLUT_LEFT_BUTTON:
          Firing_Bullets()
          print("Bullet fired!")

def KeyboardHandler(key, x, y):
    global play
    plyr_x, plyr_y, plyr_z = play.Player_class.position_plyr
    if not play.modes.end:
        
        if key == b'w' or key==b'W':
            plyr_x -= play.Player_class.spd_plyr * math.sin(math.radians(-play.Player_class.angle_plyr))
            plyr_y -= play.Player_class.spd_plyr * math.cos(math.radians(play.Player_class.angle_plyr))
            play.Player_class.position_plyr = [plyr_x, plyr_y, plyr_z]
            
        elif key==b'S' or key == b's':
            plyr_x += play.Player_class.spd_plyr * math.sin(math.radians(-play.Player_class.angle_plyr))
            plyr_y += play.Player_class.spd_plyr * math.cos(math.radians(play.Player_class.angle_plyr))
            play.Player_class.position_plyr = [plyr_x, plyr_y, plyr_z]
        
        elif key==b'D' or key == b'd':
            play.Player_class.angle_plyr -= play.Player_class.turn_plyr   
             
        elif key==b'A' or  key == b'a':
            play.Player_class.angle_plyr += play.Player_class.turn_plyr
        
            
        elif key==b'C' or  key == b'c':
            play.modes.cheat = not play.modes.cheat
            if play.modes.cheat==True:
              play.Player_class.turn_plyr= 12
            else:
              play.Player_class.turn_plyr= 6
              
        elif key==b'V' or key == b'v':
            if play.modes.fpp and play.modes.cheat:
                play.modes.cheat_vision = not play.modes.cheat_vision
                
    if key==b'R' or key == b'r':
        play=Game()

def SpecialKeyHandler(key, x, y):
    global play
    
    if key == GLUT_KEY_UP:
        play.Camera_class.radius_cam -= 6
        play.Camera_class.height_cam -= 6
        
    elif key == GLUT_KEY_DOWN:
        play.Camera_class.radius_cam += 6
        play.Camera_class.height_cam += 6
        
    elif key == GLUT_KEY_LEFT:
        play.Camera_class.angle_cam -= 3
    elif key == GLUT_KEY_RIGHT:
        play.Camera_class.angle_cam += 3
    
def Camera_setup_part():
    global play

    # Projection setup
    glMatrixMode(GL_PROJECTION)
    glLoadIdentity()
    gluPerspective(fovY, Win_Width / Win_Height, 0.1, 1500)

    # Modelview setup
    glMatrixMode(GL_MODELVIEW)
    glLoadIdentity()

    plyr_x, plyr_y, plyr_z = play.Player_class.position_plyr
    gun_x, gun_y, gun_z = play.gun.gun_point

    if play.modes.fpp:  # First Person View
        angle_rads = math.radians(play.Player_class.angle_plyr)

        # Eye position
        see_x = plyr_x + (gun_x / 2) * math.sin(angle_rads) - gun_y * math.cos(angle_rads)
        see_y = plyr_y - (gun_x / 2) * math.cos(angle_rads) - gun_y * math.sin(angle_rads)
        see_z = plyr_z + gun_z + 20

        # Look-at target
        center_x = see_x - math.sin(-angle_rads) * 100
        center_y = see_y - math.cos(-angle_rads) * 100
        center_z = see_z

        # Cheat Vision: static above-head cam
        if play.modes.cheat and play.modes.cheat_vision:
            see_x, see_y, see_z = plyr_x, plyr_y, plyr_z + 160
            center_x, center_y, center_z = see_x + 100, see_y, see_z

    else:  # Third Person View
        angle_rads = math.radians(play.Camera_class.angle_cam)
        see_x = play.Camera_class.radius_cam * math.sin(angle_rads)
        see_y = play.Camera_class.radius_cam * math.cos(angle_rads)
        see_z = play.Camera_class.height_cam
        center_x, center_y, center_z = 0, 0, 0

    # Apply camera transformation
    gluLookAt(see_x, see_y, see_z,
              center_x, center_y, center_z,
              0, 0, 1)


def idle():
    if not play.modes.end:
        Rebirth_Enemy()
        Enemy_Movements()
        Bullets_Movements()
        Hitting_Enemy()
        Enemy_Pulse()
        
    glutPostRedisplay()

glutInit()
glutInitDisplayMode(GLUT_DOUBLE | GLUT_RGB | GLUT_DEPTH)
glutInitWindowSize(Win_Width, Win_Height)

glutInitWindowPosition(324, 0)
window = glutCreateWindow(b"Bullet Frenzy 3D")

glutDisplayFunc(Show_Display_Part)
glutKeyboardFunc(KeyboardHandler)
glutMouseFunc(MouseHandler)
glutSpecialFunc(SpecialKeyHandler)
glutIdleFunc(idle)

glutTimerFunc(100, Enemy_Spd_Update, 0)
glutMainLoop()
