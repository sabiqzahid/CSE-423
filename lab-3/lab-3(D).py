from OpenGL.GL import *
from OpenGL.GLUT import *
from OpenGL.GLU import *
from OpenGL.GLUT import GLUT_BITMAP_HELVETICA_18
import random
import math

W_Width, W_Height,GRID_LENGTH = 1000,800,900
fovY = 120

class game_info:
    def __init__(self):
      #cam
      self.camera_pos = [0, 600, 600]
      self.cam_angle = 0
      self.cam_radius = 600
      self.cam_height = 600
      # Player
      self.player_pos = [0, 0, 0]
      self.player_life = 5
      self.player_score = 0
      self.player_angle = 0
      self.player_speed = 10
      self.player_turn= 5
      # Gun-related variables
      self.gun_point=[30, 15, 80]
      self.gun_speed = 1
      #bullets
      self.missed_bullets = 0
      self.gun_bullet_size = 8
      self.bullet_speed = 10
      self.bullets = []
      self.max_misses = 10

      # Cheat Mode variables
      self.cheat_angle_margin = 0.05
      self.cheat_angle_margin_1st = self.cheat_angle_margin / 2
      # Enemy-related variables
      self.enemy_list = []
      self.enemy_speed = 0.1
      self.enemy_count = 5
      self.enemy_size = 60
      self.enemy_time=0
      #Enemy pulse
      self.pulse = 1.0
      self.pulse_time = 0
      # Modes
      self.first_person = False
      self.cheat = False
      self.cheat_vision = False
      self.over = False

run=game_info()

def showScreen():
    """
    Display function to render the game scene:
    - Clears the screen and sets up the camera.
    - Draws everything of the screen
    """
    # Clear color and depth buffers
    glClear(GL_COLOR_BUFFER_BIT | GL_DEPTH_BUFFER_BIT)
    glLoadIdentity()  # Reset modelview matrix
    glViewport(0, 0, W_Width, W_Height)  # Set viewport size

    setupCamera()  # Configure camera perspective
    tiles_boundaries()
    draw_player()
    for bullet in run.bullets:
      draw_bullet(bullet[0], bullet[1], bullet[2])
    for enemy in run.enemy_list:
      draw_enemy(*enemy)
    if run.cheat:
      cheat_mode_aim()

    # Display game info text at a fixed screen position
    draw_text(10, 770, f"Lives: {run.player_life}")
    draw_text(10, 740, f"Score: {run.player_score}")
    draw_text(10, 710, f"Missed Bullets: {run.missed_bullets}")
    if run.cheat:
      draw_text(10, 680, "[CHEAT MODE ON]")
    # Swap buffers for smooth rendering (double buffering)
    glutSwapBuffers()

def draw_player():
    global run

    glPushMatrix()

    # Move to player position and apply rotation around Z-axis
    glTranslatef(run.player_pos[0], run.player_pos[1], run.player_pos[2])
    glRotatef(run.player_angle, 0, 0, 1)

    if run.over:
        glRotatef(-90, 1, 0, 0)

    leg_gap = 30
    leg_height = 50

    # Draw right leg
    glPushMatrix()
    glColor3f(0.0, 0.0, 1.0)
    gluCylinder(gluNewQuadric(), 5, 10, leg_height, 10, 10)
    glPopMatrix()

    # Draw left leg (offset by leg_gap in x-direction)
    glPushMatrix()
    glTranslatef(leg_gap, 0, 0)
    glColor3f(0.0, 0.0, 1.0)
    gluCylinder(gluNewQuadric(), 5, 10, leg_height, 10, 10)
    glPopMatrix()

    # Move to center of torso above legs and draw body
    body_height = 40
    glTranslatef(leg_gap / 2, 0, leg_height + 20)
    glColor3f(84/255, 107/255, 48/255)
    glutSolidCube(body_height)

    # Draw head above body
    glPushMatrix()
    glTranslatef(0, 0, body_height)
    glColor3f(0.0, 0.0, 0.0)
    gluSphere(gluNewQuadric(), 20, 10, 10)
    glPopMatrix()

    # Arms setup
    arm_length = 50
    arm_offset = 60

    # Left arm (to the side and down)
    glPushMatrix()
    glTranslatef(body_height / 2, -arm_offset, 10)
    glRotatef(-90, 1, 0, 0)
    glColor3f(253/255, 222/255, 189/255)
    gluCylinder(gluNewQuadric(), 4, 8, arm_length, 10, 10)
    glPopMatrix()

    # Right arm (mirror on x-axis)
    glPushMatrix()
    glTranslatef(-body_height / 2, -arm_offset, 10)
    glRotatef(-90, 1, 0, 0)
    glColor3f(253/255, 222/255, 189/255)
    gluCylinder(gluNewQuadric(), 4, 8, arm_length, 10, 10)
    glPopMatrix()

    # Draw gun in front of player
    glPushMatrix()
    glTranslatef(0, -arm_offset - 40, 10)
    glRotatef(-90, 1, 0, 0)
    glColor3f(193/255, 191/255, 192/255)
    gluCylinder(gluNewQuadric(), 1, 10, 80, 10, 10)
    glPopMatrix()

    glPopMatrix()


def tiles_boundaries():
    global GRID_LENGTH

    tile_size=100
    floor_limit=GRID_LENGTH+10

    x_vals = range(-GRID_LENGTH, floor_limit, tile_size)
    y_vals = range(-GRID_LENGTH, floor_limit, tile_size)

    glBegin(GL_QUADS)
    for x in x_vals:
      for y in y_vals:
        #Checkerboard pattern
        if (x + y)%(tile_size*2)==0:
            glColor3f(1.0, 1.0, 1.0)
        else:
            glColor3f(0.7, 0.6, 0.9)

        # Draw individual quad on the floor
        glVertex3f(x, y, 0)
        glVertex3f(x + tile_size, y, 0)
        glVertex3f(x + tile_size, y + tile_size, 0)
        glVertex3f(x, y + tile_size, 0)

    # Draw vertical boundary walls

    # Green Left Wall
    glColor3f(0.0, 1.0, 0.0)
    glVertex3f(-GRID_LENGTH, -GRID_LENGTH, 0)
    glVertex3f(-GRID_LENGTH, GRID_LENGTH + tile_size, 0)
    glVertex3f(-GRID_LENGTH, GRID_LENGTH + tile_size, 100)
    glVertex3f(-GRID_LENGTH, -GRID_LENGTH, 100)

    # Blue Right Wall
    glColor3f(0.0, 0.0, 1.0)
    right_wall_x = GRID_LENGTH + tile_size
    glVertex3f(right_wall_x, -GRID_LENGTH, 0)
    glVertex3f(right_wall_x, GRID_LENGTH + tile_size, 0)
    glVertex3f(right_wall_x, GRID_LENGTH + tile_size, 100)
    glVertex3f(right_wall_x, -GRID_LENGTH, 100)

    # White Back Wall (bottom boundary visually)
    glColor3f(1.0, 1.0, 1.0)
    glVertex3f(-GRID_LENGTH, GRID_LENGTH + tile_size, 0)
    glVertex3f(right_wall_x, GRID_LENGTH + tile_size, 0)
    glVertex3f(right_wall_x, GRID_LENGTH + tile_size, 100)
    glVertex3f(-GRID_LENGTH, GRID_LENGTH + tile_size, 100)

    # Cyan Front Wall (top visually)
    glColor3f(0.0, 1.0, 1.0)
    glVertex3f(-GRID_LENGTH, -GRID_LENGTH, 0)
    glVertex3f(right_wall_x, -GRID_LENGTH, 0)
    glVertex3f(right_wall_x, -GRID_LENGTH, 100)
    glVertex3f(-GRID_LENGTH, -GRID_LENGTH, 100)
    glEnd()


def draw_text(x, y, text, font=GLUT_BITMAP_HELVETICA_18):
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
    for ch in text:
        glutBitmapCharacter(font, ord(ch))
    
    # Restore original projection and modelview matrices
    glPopMatrix()
    glMatrixMode(GL_PROJECTION)
    glPopMatrix()
    glMatrixMode(GL_MODELVIEW)

def fire_bullet():
  global run
  if not run.over:

    angle_rad = math.radians(run.player_angle + 90 / 2)
    x,y,z=run.player_pos
    a,b,c=run.gun_point
    # Bullet spawn coordinates
    b_x = x +a * math.sin(angle_rad) -b* math.cos(angle_rad)
    b_y =y -a * math.cos(angle_rad) -b* math.sin(angle_rad)
    b_z = z +c

    # Append bullet to bullet list: [x, y, z, angle]
    run.bullets.append([b_x, b_y, b_z, run.player_angle])

def move_bullets():
    global run
    a = []
    for bullet in run.bullets:
        angle = math.radians(bullet[3] - 90)
        # Move bullet forward
        bullet[0] += run.bullet_speed * math.cos(angle)
        bullet[1] += run.bullet_speed * math.sin(angle)
        # Check out of bounds
        if (bullet[0] > GRID_LENGTH + 100 or bullet[0] < -GRID_LENGTH or
            bullet[1] > GRID_LENGTH + 100 or bullet[1] < -GRID_LENGTH):
            a.append(bullet)
            run.missed_bullets+=1
            print(f"Bullet missed! Total misses: {run.missed_bullets}")
    # Remove bullets marked for deletion
    for b in a:
        if b in run.bullets:
            run.bullets.remove(b)
            a.remove(b)
    if run.missed_bullets >= run.max_misses:
        print(f'Your Final Score {run.player_score}')
        run.over = True
        run.cheat=False
        run.enemy_list=[]
        run.bullets=[]

def draw_bullet(x, y, z):
    global run
    glPushMatrix()
    glTranslatef(x, y, z)
    glRotatef(-90, 1, 0, 0)
    glColor3f(1, 0, 0)
    glutSolidCube(run.gun_bullet_size)
    glPopMatrix()

def spawn_enemies():
  global run
  if not run.over:
    for i in range(len(run.enemy_list),run.enemy_count,1):
        while True:
            x = random.uniform(-GRID_LENGTH + 100, GRID_LENGTH - 100)
            y = random.uniform(-GRID_LENGTH + 100, GRID_LENGTH - 100)
            # Ensure enemy is not too close to player
            dx = run.player_pos[0] - x
            dy = run.player_pos[1] - y
            distance = math.hypot(dx, dy)
            if distance > 200:
                break
        run.enemy_list.append([x, y, 0])  # z = 0
def move_enemies():
    global run

    for enemy in run.enemy_list:  # copy list to allow removal inside loop
        dx = run.player_pos[0] - enemy[0]
        dy = run.player_pos[1] - enemy[1]
        distance = math.hypot(dx, dy)
        if distance < 60:
            run.player_life -= 1
            print(f"Enemy touched player! Life remaining: {run.player_life}")
            run.enemy_list.remove(enemy)
            spawn_enemies()
            if run.player_life <= 0:
                print(f'Your Final Score {run.player_score}')
                run.over = True
                run.cheat = False
                run.enemy_list=[]
                run.bullets=[]
            continue
        # Move toward player
        angle = math.atan2(dy, dx)
        enemy[0] += run.enemy_speed * math.cos(angle)
        enemy[1] += run.enemy_speed * math.sin(angle)

def draw_enemy(x, y, z):
    global run
    glPushMatrix()
    glTranslatef(x, y, z + 35)  # Base + body center
    glScalef(run.pulse, run.pulse, run.pulse)
    # Red lower body
    glColor3f(1, 0, 0)
    gluSphere(gluNewQuadric(), 35, 10, 10)
    # Black upper head
    glTranslatef(0, 0, 50)
    glColor3f(0, 0, 0)
    gluSphere(gluNewQuadric(), 15, 10, 10)
    glPopMatrix()

def hit_enemy():
    global run
    for bullet in run.bullets[:]:
        bx, by = bullet[0], bullet[1]
        for enemy in run.enemy_list[:]:
            ex, ey = enemy[0], enemy[1]
            dist = math.hypot(bx - ex, by - ey)
            if dist <= run.enemy_size:
                run.player_score += 1
                run.bullets.remove(bullet)
                run.enemy_list.remove(enemy)
                spawn_enemies()
                break

def pulse_enemy():
    run.pulse_time += 0.01
    run.pulse = 1.0 + 0.5 * math.sin(run.pulse_time)

def cheat_mode_aim():
    global run
    # Step 1: Get angles to all enemies
    for i in run.enemy_list:
        d_x = run.player_pos[0]-i[0]
        d_y = run.player_pos[1]-i[1]
        angle_to_enemy = math.degrees(math.atan2(d_y, d_x)) - 90
        angle_to_enemy = (angle_to_enemy + 360) % 360
        angle_diff = abs((run.player_angle - angle_to_enemy + 540) % 360 - 180)

        # Step 2: Auto-fire based on tolerance
        if run.first_person:
            if angle_diff <= run.cheat_angle_margin_1st:
                fire_bullet()
                break
        else:
            if angle_diff <= run.cheat_angle_margin:
                fire_bullet()
                break

    # Step 3: Slight rotation toward enemy for visual effect
    run.player_angle = (run.player_angle + run.player_turn / 50) % 360

def mouseListener(button, state, x, y):
    global run
    if run.over or state != GLUT_DOWN:
        return
    if button == GLUT_LEFT_BUTTON:
        fire_bullet()
        print("Bullet fired!")
    elif button == GLUT_RIGHT_BUTTON:
        run.first_person = not run.first_person
        run.cheat_vision = False

def keyboardListener(key, x, y):
    global run
    px, py, pz = run.player_pos
    if not run.over:
        if key == b'w':
            px -= run.player_speed * math.sin(math.radians(-run.player_angle))
            py -= run.player_speed * math.cos(math.radians(run.player_angle))
            run.player_pos = [px, py, pz]
        elif key == b's':
            px += run.player_speed * math.sin(math.radians(-run.player_angle))
            py += run.player_speed * math.cos(math.radians(run.player_angle))
            run.player_pos = [px, py, pz]
        elif key == b'a':
            run.player_angle += run.player_turn
        elif key == b'd':
            run.player_angle -= run.player_turn
        elif key == b'c':
            run.cheat = not run.cheat
            if run.cheat:
              run.player_turn= 10
            else:
              run.player_turn= 5.5
        elif key == b'v':
            if run.first_person and run.cheat:
                run.cheat_vision = not run.cheat_vision
    if key == b'r':
        run=game_info()

def specialKeyListener(key, x, y):
    global run
    if key == GLUT_KEY_LEFT:
        run.cam_angle -= 4
    elif key == GLUT_KEY_RIGHT:
        run.cam_angle += 4
    elif key == GLUT_KEY_UP:
        run.cam_radius -= 8
        run.cam_height -= 8
    elif key == GLUT_KEY_DOWN:
        run.cam_radius += 8
        run.cam_height += 8


def setupCamera():
    global run
    glMatrixMode(GL_PROJECTION)
    glLoadIdentity()
    gluPerspective(fovY, W_Width/W_Height, 0.1, 1500)
    glMatrixMode(GL_MODELVIEW)
    glLoadIdentity()
    a,b,c=run.player_pos
    x,y,z=run.gun_point
    if run.first_person:
        angle_rad = math.radians(run.player_angle)

        eye_x = a + x/2 * math.sin(angle_rad) - y * math.cos(angle_rad)
        eye_y = b - x/2 * math.cos(angle_rad) - y * math.sin(angle_rad)
        eye_z = c + z + 20

        center_x = eye_x - math.sin(-angle_rad) * 100
        center_y = eye_y - math.cos(-angle_rad) * 100
        center_z = eye_z

        # Cheat Vision: static above-head cam
        if run.cheat and run.cheat_vision:
            eye_x = a
            eye_y = b
            eye_z = c + 160
            center_x = eye_x + 100
            center_y = eye_y
            center_z = eye_z
        gluLookAt(eye_x, eye_y, eye_z,
                  center_x, center_y, center_z,
                  0, 0, 1)
    else:
        angle_rad = math.radians(run.cam_angle)
        gluLookAt(run.cam_radius * math.sin(angle_rad), run.cam_radius * math.cos(angle_rad), run.cam_height,
                  0, 0, 0,
                  0, 0, 1)

def idle():
    if not run.over:
        spawn_enemies()
        move_enemies()
        move_bullets()
        hit_enemy()
        pulse_enemy()
    glutPostRedisplay()

def update_enemy_speed(value):
    global run
    # Increase the enemy speed over time 
    run.enemy_speed = 0.25 + 10 * (run.enemy_time / 60)
    # Increase the time count for every timer call (every second)
    run.enemy_time += 0.01
    # Set the timer to call this function again after 1000ms (1 second)
    glutTimerFunc(1000, update_enemy_speed, 0)

glutInit()
glutInitDisplayMode(GLUT_DOUBLE | GLUT_RGB | GLUT_DEPTH) 
glutInitWindowSize(W_Width, W_Height) 
glutInitWindowPosition(225, 0)  
wind = glutCreateWindow(b"Bullet Frenzy 3D")  #

glutDisplayFunc(showScreen) 
glutKeyboardFunc(keyboardListener)  #
glutSpecialFunc(specialKeyListener)
glutMouseFunc(mouseListener)
glutIdleFunc(idle)  
glutTimerFunc(100, update_enemy_speed, 0)
glutMainLoop()  