import math
import random
import time
from OpenGL.GL import *
from OpenGL.GLU import *
from OpenGL.GLUT import *

# Game Constants
WINDOW_WIDTH = 800
WINDOW_HEIGHT = 600
FPS = 60
FRAME_TIME = 1.0 / FPS  # Target time per frame

# Game States
STATE_PLAYING = 0
STATE_PAUSED = 1
STATE_GAME_OVER = 2
STATE_WIN = 3

# Game Boundaries
BOUND_X = 100
BOUND_Z = 100

class Bullet:
    def __init__(self, x, y, z, vel_z, color, is_player=True):
        self.x = x
        self.y = y
        self.z = z
        self.vel_z = vel_z
        self.color = color
        self.is_player = is_player
        self.radius = 0.5
        
    def update(self, dt):
        self.z += self.vel_z * dt
        
    def draw(self):
        glPushMatrix()
        glTranslatef(self.x, self.y, self.z)
        glColor3f(*self.color)
        
        # Draw 3D bullet as a sphere
        quadric = gluNewQuadric()
        gluSphere(quadric, self.radius, 8, 8)
        gluDeleteQuadric(quadric)
        
        glPopMatrix()

class Enemy:
    def __init__(self, x, z, enemy_type, round_num):
        self.x = x
        self.y = 5  # Height above ground
        self.z = z
        self.type = enemy_type
        self.round_num = round_num
        self.rotation = 0
        
        # Set properties based on type
        if enemy_type == "basic":
            self.max_health = 3  # Low health (3 hits)
            self.size = 3
            self.vel_x = 8 + (round_num - 1) * 3
            self.vel_z = -5
            self.fire_rate = 2.0
            self.color = (1.0, 0.0, 0.0)
        elif enemy_type == "helicopter":
            self.max_health = 5  # Moderate health (5 hits)
            self.size = 4
            self.vel_x = 0
            self.vel_z = 0
            self.fire_rate = 1.5
            self.color = (1.0, 0.5, 0.0)
            self.rotor_angle = 0
        else:  # jet
            self.max_health = 1  # Very low health (1 hit)
            self.size = 3.5
            self.vel_x = 15 + (round_num - 1) * 5
            self.vel_z = -3
            self.vel_y = 8  # Jets move vertically
            self.fire_rate = 3.0
            self.color = (0.0, 1.0, 1.0)
            self.y_max = 25  # Half of screen height in 3D units
            
        self.health = self.max_health
        self.last_fire = 0
        self.direction = 1 if random.random() > 0.5 else -1
        self.hit_flash = 0  # Flash effect when hit
        
    def update(self, dt):
        self.x += self.vel_x * self.direction * dt
        self.z += self.vel_z * dt
        
        # Update hit flash effect
        if self.hit_flash > 0:
            self.hit_flash -= dt
        
        # Jet vertical movement
        if self.type == "jet":
            self.y += self.vel_y * dt
            # Limit vertical movement to half screen
            if self.y > self.y_max:
                self.y = self.y_max
                self.vel_y = -abs(self.vel_y)  # Move down
            elif self.y < 5:
                self.y = 5
                self.vel_y = abs(self.vel_y)  # Move up
        
        # Bounce off walls
        if self.x <= -BOUND_X + 10 or self.x >= BOUND_X - 10:
            self.direction *= -1
            
        # Update helicopter rotor
        if self.type == "helicopter":
            self.rotor_angle += 500 * dt
            
    def fire(self, current_time):
        if current_time - self.last_fire > self.fire_rate:
            self.last_fire = current_time
            return Bullet(self.x, self.y - 2, self.z, -60, (1.0, 0.0, 0.0), False)
        return None
    
    def take_damage(self):
        self.health -= 1
        self.hit_flash = 0.2  # Flash white for 0.2 seconds
        return self.health <= 0
        
    def draw(self):
        glPushMatrix()
        glTranslatef(self.x, self.y, self.z)
        
        # Flash white when hit
        if self.hit_flash > 0:
            flash_intensity = self.hit_flash / 0.2
            glColor3f(1.0, flash_intensity, flash_intensity)
        
        if self.type == "basic":
            # Point towards player (rotate 180 degrees to face player)
            glRotatef(180, 0, 1, 0)
            
            # Scale down to 70% of player size
            glScalef(1, 1, 1)
            
            # Use same model as player but red color (unless flashing)
            if self.hit_flash <= 0:
                glColor3f(*self.color)
            
            # Fuselage (same as player)
            glPushMatrix()
            glScalef(1, 1, 3)
            glutSolidSphere(1, 12, 12)
            glPopMatrix()
            
            # Cockpit (darker red)
            if self.hit_flash <= 0:
                glColor3f(0.5, 0.0, 0.0)
            glPushMatrix()
            glTranslatef(0, 0.5, 1)
            glutSolidSphere(0.7, 8, 8)
            glPopMatrix()
            
            # Wings (back to main color)
            if self.hit_flash <= 0:
                glColor3f(*self.color)
            glPushMatrix()
            glScalef(8, 0.2, 1.5)
            glutSolidCube(1)
            glPopMatrix()
            
            # Engines (under wings)
            glColor3f(0.3, 0.3, 0.3)
            for x_pos in [-2, 2]:
                glPushMatrix()
                glTranslatef(x_pos, -0.5, 0)
                glRotatef(90, 1, 0, 0)
                quadric = gluNewQuadric()
                gluCylinder(quadric, 0.3, 0.3, 2, 8, 1)
                gluDeleteQuadric(quadric)
                glPopMatrix()
            
            # Tail
            if self.hit_flash <= 0:
                glColor3f(*self.color)
            glPushMatrix()
            glTranslatef(0, 1, -2.5)
            glScalef(0.2, 2, 1)
            glutSolidCube(1)
            glPopMatrix()
            
            # Tail fin
            glPushMatrix()
            glTranslatef(0, 0, -2.5)
            glRotatef(90, 0, 0, 1)
            glScalef(2, 0.2, 1)
            glutSolidCube(1)
            glPopMatrix()
            
        elif self.type == "helicopter":
            # Draw helicopter
            if self.hit_flash <= 0:
                glColor3f(*self.color)
            
            # Body (sphere)
            quadric = gluNewQuadric()
            gluSphere(quadric, 2, 12, 12)
            gluDeleteQuadric(quadric)
            
            # Rotor (rotating cross)
            glPushMatrix()
            glTranslatef(0, 2.5, 0)
            glRotatef(self.rotor_angle, 0, 1, 0)
            glColor3f(0.3, 0.3, 0.3)
            
            # Rotor blade 1
            glPushMatrix()
            glScalef(8, 0.1, 0.3)
            glutSolidCube(1)
            glPopMatrix()
            
            # Rotor blade 2
            glPushMatrix()
            glRotatef(90, 0, 1, 0)
            glScalef(8, 0.1, 0.3)
            glutSolidCube(1)
            glPopMatrix()
            
            glPopMatrix()
            
            # Tail
            if self.hit_flash <= 0:
                glColor3f(*self.color)
            glPushMatrix()
            glTranslatef(0, 0, -3)
            glScalef(0.5, 0.5, 3)
            glutSolidCube(1)
            glPopMatrix()
            
        else:  # jet (more realistic fighter jet)
            if self.hit_flash <= 0:
                glColor3f(*self.color)
            
            # Main fuselage (longer, sleeker)
            glPushMatrix()
            glRotatef(90, 1, 0, 0)
            glScalef(1, 1.5, 1)  # Elongated body
            quadric = gluNewQuadric()
            gluCylinder(quadric, 0.8, 0.3, 6, 10, 1)
            gluDeleteQuadric(quadric)
            glPopMatrix()
            
            # Nose cone
            glPushMatrix()
            glTranslatef(0, 0, 3)
            glRotatef(90, 1, 0, 0)
            quadric = gluNewQuadric()
            gluCylinder(quadric, 0, 0.8, 1.5, 8, 1)
            gluDeleteQuadric(quadric)
            glPopMatrix()
            
            # Delta wings (swept back)
            glPushMatrix()
            glTranslatef(0, 0, -1)
            
            # Left delta wing
            glPushMatrix()
            glRotatef(-35, 0, 1, 0)
            glTranslatef(-1.5, 0, -1)
            glScalef(3, 0.1, 2)
            glutSolidCube(1)
            glPopMatrix()
            
            # Right delta wing  
            glPushMatrix()
            glRotatef(35, 0, 1, 0)
            glTranslatef(1.5, 0, -1)
            glScalef(3, 0.1, 2)
            glutSolidCube(1)
            glPopMatrix()
            
            glPopMatrix()
            
            # Vertical stabilizer (tail fin)
            glPushMatrix()
            glTranslatef(0, 0, -3)
            glRotatef(15, 1, 0, 0)
            glScalef(0.1, 2, 1.5)
            glutSolidCube(1)
            glPopMatrix()
            
            # Twin engines
            glColor3f(0.2, 0.2, 0.2)
            for x_pos in [-0.7, 0.7]:
                glPushMatrix()
                glTranslatef(x_pos, -0.3, -2.5)
                glRotatef(90, 1, 0, 0)
                quadric = gluNewQuadric()
                gluCylinder(quadric, 0.3, 0.25, 2, 6, 1)
                gluDeleteQuadric(quadric)
                glPopMatrix()
            
        glPopMatrix()
        
        # Draw health bar (billboard style)
        self.draw_health_bar()
        
    def draw_health_bar(self):
        glPushMatrix()
        glTranslatef(self.x, self.y + 4, self.z)
        
        # Save current GL state and disable lighting/color material
        glDisable(GL_LIGHTING)
        glDisable(GL_COLOR_MATERIAL)
        
        # Make health bar larger and more visible
        bar_width = 3
        bar_height = 0.6
        
        # Background (dark gray)
        glColor3f(0.2, 0.2, 0.2)
        glBegin(GL_QUADS)
        glVertex3f(-bar_width/2, 0, 0)
        glVertex3f(bar_width/2, 0, 0)
        glVertex3f(bar_width/2, bar_height, 0)
        glVertex3f(-bar_width/2, bar_height, 0)
        glEnd()
        
        # Health bar (color based on health percentage)
        health_percent = self.health / self.max_health
        
        # Set color based on health with proper state management
        if health_percent > 0.6:
            # Green when healthy
            glColor3f(0.0, 1.0, 0.0)
        elif health_percent > 0.3:
            # Yellow when damaged  
            glColor3f(1.0, 1.0, 0.0)
        else:
            # Red when critical
            glColor3f(1.0, 0.0, 0.0)
        
        # Draw the health bar fill
        if health_percent > 0:  # Only draw if there's health
            glBegin(GL_QUADS)
            glVertex3f(-bar_width/2, 0, 0.01)
            glVertex3f(-bar_width/2 + bar_width * health_percent, 0, 0.01)
            glVertex3f(-bar_width/2 + bar_width * health_percent, bar_height, 0.01)
            glVertex3f(-bar_width/2, bar_height, 0.01)
            glEnd()
        
        # Re-enable lighting and color material
        glEnable(GL_COLOR_MATERIAL)
        glEnable(GL_LIGHTING)
        glPopMatrix()

class PowerUp:
    def __init__(self, x, z, power_type):
        self.x = x
        self.y = 3
        self.z = z
        self.type = power_type
        self.size = 2
        self.rotation = 0
        self.collected = False
        self.bob_offset = random.random() * math.pi * 2
        self.lifetime = 10.0  # Despawn after 10 seconds
        
        if power_type == 1:  # Fire rate
            self.color = (0.5, 0.0, 0.5)
        elif power_type == 2:  # Invincibility
            self.color = (0.0, 0.0, 1.0)
        else:  # Speed
            self.color = (0.0, 1.0, 0.0)
            
    def update(self, dt):
        self.rotation += 100 * dt
        self.lifetime -= dt
        
    def draw(self):
        if not self.collected:
            # Bobbing effect
            bob = math.sin(time.time() * 2 + self.bob_offset) * 0.5
            
            glPushMatrix()
            glTranslatef(self.x, self.y + bob, self.z)
            glRotatef(self.rotation, 0, 1, 0)
            glColor3f(*self.color)
            
            # Draw star-shaped powerup using octahedron
            glScalef(self.size, self.size, self.size)
            glutSolidOctahedron()
            
            # Add glowing effect with wireframe
            glColor3f(self.color[0] * 0.5, self.color[1] * 0.5, self.color[2] * 0.5)
            glLineWidth(2)
            glutWireOctahedron()
            glLineWidth(1)
            
            glPopMatrix()

class Player:
    def __init__(self):
        self.x = 0
        self.y = 5
        self.z = -30
        self.width = 4
        self.height = 4
        self.vel = 30
        self.lives = 5
        self.invincible = False
        self.invincible_timer = 0
        self.fire_rate = 0.5
        self.last_fire = 0
        self.bullet_color = (1.0, 1.0, 0.0)
        self.speed_boost = 1.0
        self.speed_boost_timer = 0
        self.fire_boost = 1.0
        self.fire_boost_timer = 0
        self.respawn_time = 0
        self.roll = 0  # Banking angle when turning
        
    def move(self, dx, dz, dt):
        self.x += dx * self.vel * self.speed_boost * dt
        self.z += dz * self.vel * self.speed_boost * dt
        
        # Banking effect
        self.roll = -dx * 15
        
        # Keep within bounds
        self.x = max(-BOUND_X + 5, min(BOUND_X - 5, self.x))
        self.z = max(-BOUND_Z + 5, min(BOUND_Z - 5, self.z))
        
    def fire(self, current_time):
        if current_time - self.last_fire > self.fire_rate * self.fire_boost:
            self.last_fire = current_time
            return Bullet(self.x, self.y, self.z + 3, 60, self.bullet_color, True)
        return None
        
    def apply_powerup(self, powerup_type):
        if powerup_type == 1:  # Fire rate (10 seconds)
            self.fire_boost = 0.5
            self.fire_boost_timer = 10.0
            self.bullet_color = (0.5, 0.0, 0.5)
        elif powerup_type == 2:  # Invincibility (5 seconds)
            self.invincible = True
            self.invincible_timer = 5.0
        else:  # Speed (10 seconds)
            self.speed_boost = 1.5
            self.speed_boost_timer = 10.0
            
    def update(self, dt):
        # Update invincibility
        if self.invincible:
            self.invincible_timer -= dt
            if self.invincible_timer <= 0:
                self.invincible = False
        
        # Update speed boost
        if self.speed_boost_timer > 0:
            self.speed_boost_timer -= dt
            if self.speed_boost_timer <= 0:
                self.speed_boost = 1.0
        
        # Update fire rate boost
        if self.fire_boost_timer > 0:
            self.fire_boost_timer -= dt
            if self.fire_boost_timer <= 0:
                self.fire_boost = 1.0
                self.bullet_color = (1.0, 1.0, 0.0)  # Back to yellow
                
        if self.respawn_time > 0:
            self.respawn_time -= dt
            self.invincible = self.respawn_time > 0
            
    def respawn(self):
        self.x = 0
        self.z = -30
        self.respawn_time = 3.0
        self.invincible = True
        
    def draw(self):
        glPushMatrix()
        glTranslatef(self.x, self.y, self.z)
        glRotatef(self.roll, 0, 0, 1)  # Banking effect
        
        # Flash if invincible
        if self.invincible and int(time.time() * 10) % 2 == 0:
            glColor3f(1.0, 1.0, 1.0)
        else:
            glColor3f(0.0, 0.5, 1.0)
            
        # Fuselage
        glPushMatrix()
        glScalef(1, 1, 3)
        glutSolidSphere(1, 12, 12)
        glPopMatrix()
        
        # Cockpit
        glColor3f(0.2, 0.2, 0.5)
        glPushMatrix()
        glTranslatef(0, 0.5, 1)
        glutSolidSphere(0.7, 8, 8)
        glPopMatrix()
        
        # Wings
        glColor3f(0.0, 0.4, 0.9)
        glPushMatrix()
        glScalef(8, 0.2, 1.5)
        glutSolidCube(1)
        glPopMatrix()
        
        # Engines (under wings)
        glColor3f(0.3, 0.3, 0.3)
        for x_pos in [-2, 2]:
            glPushMatrix()
            glTranslatef(x_pos, -0.5, 0)
            glRotatef(90, 1, 0, 0)
            quadric = gluNewQuadric()
            gluCylinder(quadric, 0.3, 0.3, 2, 8, 1)
            gluDeleteQuadric(quadric)
            glPopMatrix()
        
        # Tail
        glColor3f(0.0, 0.4, 0.9)
        glPushMatrix()
        glTranslatef(0, 1, -2.5)
        glScalef(0.2, 2, 1)
        glutSolidCube(1)
        glPopMatrix()
        
        # Tail fin
        glPushMatrix()
        glTranslatef(0, 0, -2.5)
        glRotatef(90, 0, 0, 1)
        glScalef(2, 0.2, 1)
        glutSolidCube(1)
        glPopMatrix()
        
        glPopMatrix()

class Game:
    def __init__(self):
        self.player = Player()
        self.enemies = []
        self.bullets = []
        self.powerups = []
        self.score = 0
        self.round = 1
        self.state = STATE_PLAYING
        self.keys = {}
        self.last_enemy_spawn = 0
        self.enemy_spawn_rate = 3.0
        self.last_powerup_spawn = 0
        self.powerup_spawn_rate = 5.0
        self.dt = 0.016
        self.last_time = time.time()
        self.last_frame_time = time.time()  # For frame rate limiting
        self.camera_distance = 50
        self.camera_height = 30
        self.ground_scroll_offset = 0  # For scrolling ground effect
        self.grid_spacing = 20  # Grid line spacing
        
    def spawn_enemy(self, current_time):
        spawn_rate = self.enemy_spawn_rate - (self.round - 1) * 0.5
        if current_time - self.last_enemy_spawn > spawn_rate:
            self.last_enemy_spawn = current_time
            x = random.uniform(-BOUND_X + 20, BOUND_X - 20)
            z = BOUND_Z - 10
            
            if self.round == 1:
                enemy_type = "basic"
            elif self.round == 2:
                enemy_type = random.choice(["basic", "helicopter"])
            else:
                enemy_type = random.choice(["basic", "helicopter", "jet"])
                
            self.enemies.append(Enemy(x, z, enemy_type, self.round))
            
    def spawn_powerup(self, current_time):
        if self.score >= 10 and current_time - self.last_powerup_spawn > self.powerup_spawn_rate:
            self.last_powerup_spawn = current_time
            x = random.uniform(-BOUND_X + 20, BOUND_X - 20)
            z = random.uniform(-BOUND_Z/2, BOUND_Z/2)
            power_type = random.randint(1, 3)
            self.powerups.append(PowerUp(x, z, power_type))
            
    def check_collisions(self):
        # Check bullet collisions with enemies
        for bullet in self.bullets[:]:
            if bullet.is_player:
                for enemy in self.enemies[:]:
                    dist = math.sqrt((bullet.x - enemy.x)**2 + (bullet.y - enemy.y)**2 + (bullet.z - enemy.z)**2)
                    if dist < enemy.size + bullet.radius:
                        if enemy.take_damage():
                            self.enemies.remove(enemy)
                            self.score += 1
                            self.check_round_progress()
                        if bullet in self.bullets:
                            self.bullets.remove(bullet)
                        break
            else:
                # Check enemy bullet collision with player
                if not self.player.invincible:
                    dist = math.sqrt((bullet.x - self.player.x)**2 + (bullet.y - self.player.y)**2 + (bullet.z - self.player.z)**2)
                    if dist < 3:
                        self.player.lives -= 1
                        self.player.respawn()
                        if bullet in self.bullets:
                            self.bullets.remove(bullet)
                        if self.player.lives <= 0:
                            self.state = STATE_GAME_OVER
                            
        # Check enemy collision with player
        if not self.player.invincible:
            for enemy in self.enemies[:]:
                dist = math.sqrt((enemy.x - self.player.x)**2 + (enemy.y - self.player.y)**2 + (enemy.z - self.player.z)**2)
                if dist < enemy.size + 2:
                    self.player.lives -= 1
                    self.player.respawn()
                    self.enemies.remove(enemy)
                    if self.player.lives <= 0:
                        self.state = STATE_GAME_OVER
                        
        # Check powerup collection
        for powerup in self.powerups[:]:
            if not powerup.collected:
                dist = math.sqrt((powerup.x - self.player.x)**2 + (powerup.y - self.player.y)**2 + (powerup.z - self.player.z)**2)
                if dist < powerup.size + 2:
                    self.player.apply_powerup(powerup.type)
                    powerup.collected = True
                    self.powerups.remove(powerup)
                    
        # Remove out of bounds bullets
        for bullet in self.bullets[:]:
            if abs(bullet.z) > BOUND_Z + 10:
                self.bullets.remove(bullet)
                
        # Remove out of bounds enemies
        for enemy in self.enemies[:]:
            if enemy.z < -BOUND_Z - 10:
                self.enemies.remove(enemy)
                    
    def check_round_progress(self):
        if self.score >= 60:
            self.state = STATE_WIN
        elif self.score >= 40 and self.round == 2:
            self.round = 3
        elif self.score >= 20 and self.round == 1:
            self.round = 2
            
    def update(self):
        if self.state == STATE_PAUSED or self.state == STATE_GAME_OVER or self.state == STATE_WIN:
            return
            
        current_time = time.time()
        self.dt = current_time - self.last_time
        self.last_time = current_time
        
        # Update ground scrolling effect (only when playing)
        # Scroll faster if player has speed boost
        scroll_speed = 30 * (1 + (self.player.speed_boost - 1) * 0.5)
        self.ground_scroll_offset += scroll_speed * self.dt
        if self.ground_scroll_offset >= self.grid_spacing:
            self.ground_scroll_offset -= self.grid_spacing  # Reset when we've scrolled one grid unit
        
        # Player movement (fixed controls)
        dx = dz = 0
        if self.keys.get(GLUT_KEY_LEFT):
            dx = 1  # Fixed: now moves right
        if self.keys.get(GLUT_KEY_RIGHT):
            dx = -1  # Fixed: now moves left
        if self.keys.get(GLUT_KEY_UP):
            dz = 1
        if self.keys.get(GLUT_KEY_DOWN):
            dz = -1
            
        self.player.move(dx, dz, self.dt)
        self.player.update(self.dt)
        
        # Auto-fire
        bullet = self.player.fire(current_time)
        if bullet:
            self.bullets.append(bullet)
            
        # Spawn enemies and powerups
        self.spawn_enemy(current_time)
        self.spawn_powerup(current_time)
        
        # Update enemies
        for enemy in self.enemies[:]:
            enemy.update(self.dt)
            bullet = enemy.fire(current_time)
            if bullet:
                self.bullets.append(bullet)
                
        # Update bullets
        for bullet in self.bullets:
            bullet.update(self.dt)
            
        # Update powerups
        for powerup in self.powerups[:]:
            powerup.update(self.dt)
            # Remove expired power-ups
            if powerup.lifetime <= 0:
                self.powerups.remove(powerup)
                
        # Check collisions
        self.check_collisions()
        
    def setup_3d_projection(self):
        glMatrixMode(GL_PROJECTION)
        glLoadIdentity()
        gluPerspective(60, WINDOW_WIDTH/WINDOW_HEIGHT, 0.1, 500)
        
    def setup_camera(self):
        glMatrixMode(GL_MODELVIEW)
        glLoadIdentity()
        
        # Third person camera following the player
        cam_x = self.player.x
        cam_y = self.player.y + self.camera_height
        cam_z = self.player.z - self.camera_distance
        
        gluLookAt(cam_x, cam_y, cam_z,  # Camera position
                  self.player.x, self.player.y, self.player.z,  # Look at player
                  0, 1, 0)  # Up vector
        
    def setup_lighting(self):
        glEnable(GL_DEPTH_TEST)
        glEnable(GL_LIGHTING)
        glEnable(GL_LIGHT0)
        glEnable(GL_COLOR_MATERIAL)
        
        # Setup light
        light_position = [0, 50, 0, 1]
        light_ambient = [0.3, 0.3, 0.3, 1]
        light_diffuse = [0.7, 0.7, 0.7, 1]
        
        glLightfv(GL_LIGHT0, GL_POSITION, light_position)
        glLightfv(GL_LIGHT0, GL_AMBIENT, light_ambient)
        glLightfv(GL_LIGHT0, GL_DIFFUSE, light_diffuse)
        
    def draw_ground(self):
        # Draw ground plane
        glColor3f(0.2, 0.5, 0.2)
        glBegin(GL_QUADS)
        glNormal3f(0, 1, 0)
        glVertex3f(-BOUND_X, 0, -BOUND_Z)
        glVertex3f(BOUND_X, 0, -BOUND_Z)
        glVertex3f(BOUND_X, 0, BOUND_Z)
        glVertex3f(-BOUND_X, 0, BOUND_Z)
        glEnd()
        
        # Draw scrolling grid lines
        glColor3f(0.3, 0.7, 0.3)
        glLineWidth(1.5)
        glBegin(GL_LINES)
        
        # Vertical lines (parallel to Z-axis) - these don't scroll
        for x in range(-BOUND_X, BOUND_X + 1, self.grid_spacing):
            glVertex3f(x, 0.01, -BOUND_Z)
            glVertex3f(x, 0.01, BOUND_Z)
        
        # Horizontal lines (parallel to X-axis) - these scroll towards the player
        # Calculate how many lines we need based on the grid spacing
        num_lines = int((BOUND_Z * 2) / self.grid_spacing) + 3
        for i in range(num_lines):
            # Calculate Z position with scrolling offset
            z = -BOUND_Z + (i * self.grid_spacing) - self.ground_scroll_offset
            # Wrap around when lines go past the boundary
            while z < -BOUND_Z:
                z += (BOUND_Z * 2)
            if z <= BOUND_Z:
                glVertex3f(-BOUND_X, 0.01, z)
                glVertex3f(BOUND_X, 0.01, z)
        
        glEnd()
        glLineWidth(1)
        
        # Draw boundaries (walls)
        glColor3f(0.5, 0.7, 0.9)
        wall_height = 20
        
        # Draw walls using quads
        glBegin(GL_QUADS)
        # Front wall
        glVertex3f(-BOUND_X, 0, BOUND_Z)
        glVertex3f(BOUND_X, 0, BOUND_Z)
        glVertex3f(BOUND_X, wall_height, BOUND_Z)
        glVertex3f(-BOUND_X, wall_height, BOUND_Z)
        glColor3f(0.5, 0.7, 0.9)
        # Back wall
        glVertex3f(-BOUND_X, 0, -BOUND_Z)
        glVertex3f(-BOUND_X, wall_height, -BOUND_Z)
        glVertex3f(BOUND_X, wall_height, -BOUND_Z)
        glVertex3f(BOUND_X, 0, -BOUND_Z)
        glColor3f(0.5, 0.7, 0.9)
        # Left wall
        glVertex3f(-BOUND_X, 0, -BOUND_Z)
        glVertex3f(-BOUND_X, 0, BOUND_Z)
        glVertex3f(-BOUND_X, wall_height, BOUND_Z)
        glVertex3f(-BOUND_X, wall_height, -BOUND_Z)
        glColor3f(0.5, 0.7, 0.9)
        # Right wall
        glVertex3f(BOUND_X, 0, -BOUND_Z)
        glVertex3f(BOUND_X, wall_height, -BOUND_Z)
        glVertex3f(BOUND_X, wall_height, BOUND_Z)
        glVertex3f(BOUND_X, 0, BOUND_Z)
        glColor3f(0.5, 0.7, 0.9)
        glEnd()
        
    def draw_text_3d(self, x, y, z, text, scale=0.02):
        glDisable(GL_LIGHTING)
        glColor3f(1.0, 1.0, 1.0)
        glPushMatrix()
        glTranslatef(x, y, z)
        glScalef(scale, scale, scale)
        for char in text:
            glutStrokeCharacter(GLUT_STROKE_ROMAN, ord(char))
        glPopMatrix()
        glEnable(GL_LIGHTING)
        
    def draw_hud_2d(self):
        # Switch to 2D projection for HUD
        glMatrixMode(GL_PROJECTION)
        glPushMatrix()
        glLoadIdentity()
        glOrtho(0, WINDOW_WIDTH, 0, WINDOW_HEIGHT, -1, 1)
        glMatrixMode(GL_MODELVIEW)
        glPushMatrix()
        glLoadIdentity()
        
        glDisable(GL_DEPTH_TEST)
        glDisable(GL_LIGHTING)
        
        # Score and Round
        glColor3f(1.0, 1.0, 1.0)
        glRasterPos2f(10, WINDOW_HEIGHT - 30)
        for char in f"Score: {self.score} | Round: {self.round}":
            glutBitmapCharacter(GLUT_BITMAP_HELVETICA_18, ord(char))
            
        # Lives
        glRasterPos2f(WINDOW_WIDTH - 150, WINDOW_HEIGHT - 30)
        for char in f"Lives: {self.player.lives}":
            glutBitmapCharacter(GLUT_BITMAP_HELVETICA_18, ord(char))
            
        # Game state messages
        if self.state == STATE_PAUSED:
            glColor3f(1.0, 1.0, 0.0)
            glRasterPos2f(WINDOW_WIDTH/2 - 50, WINDOW_HEIGHT/2)
            for char in "PAUSED":
                glutBitmapCharacter(GLUT_BITMAP_TIMES_ROMAN_24, ord(char))
            glRasterPos2f(WINDOW_WIDTH/2 - 100, WINDOW_HEIGHT/2 - 30)
            for char in "Press P to Resume | R to Restart":
                glutBitmapCharacter(GLUT_BITMAP_HELVETICA_18, ord(char))
        elif self.state == STATE_GAME_OVER:
            glColor3f(1.0, 0.0, 0.0)
            glRasterPos2f(WINDOW_WIDTH/2 - 80, WINDOW_HEIGHT/2)
            for char in "GAME OVER":
                glutBitmapCharacter(GLUT_BITMAP_TIMES_ROMAN_24, ord(char))
            glRasterPos2f(WINDOW_WIDTH/2 - 80, WINDOW_HEIGHT/2 - 30)
            for char in f"Final Score: {self.score}":
                glutBitmapCharacter(GLUT_BITMAP_HELVETICA_18, ord(char))
            glRasterPos2f(WINDOW_WIDTH/2 - 80, WINDOW_HEIGHT/2 - 60)
            for char in "Press R to Restart":
                glutBitmapCharacter(GLUT_BITMAP_HELVETICA_18, ord(char))
        elif self.state == STATE_WIN:
            glColor3f(0.0, 1.0, 0.0)
            glRasterPos2f(WINDOW_WIDTH/2 - 60, WINDOW_HEIGHT/2)
            for char in "YOU WIN!":
                glutBitmapCharacter(GLUT_BITMAP_TIMES_ROMAN_24, ord(char))
            glRasterPos2f(WINDOW_WIDTH/2 - 80, WINDOW_HEIGHT/2 - 30)
            for char in f"Final Score: {self.score}":
                glutBitmapCharacter(GLUT_BITMAP_HELVETICA_18, ord(char))
            glRasterPos2f(WINDOW_WIDTH/2 - 80, WINDOW_HEIGHT/2 - 60)
            for char in "Press R to Restart":
                glutBitmapCharacter(GLUT_BITMAP_HELVETICA_18, ord(char))
                
        # Power-up indicators with timers
        if self.player.invincible:
            glColor3f(0.0, 0.0, 1.0)
            glRasterPos2f(10, 50)
            for char in f"INVINCIBLE: {self.player.invincible_timer:.1f}s":
                glutBitmapCharacter(GLUT_BITMAP_HELVETICA_18, ord(char))
                
        if self.player.fire_boost_timer > 0:
            glColor3f(0.5, 0.0, 0.5)
            glRasterPos2f(10, 80)
            for char in f"RAPID FIRE: {self.player.fire_boost_timer:.1f}s":
                glutBitmapCharacter(GLUT_BITMAP_HELVETICA_18, ord(char))
                
        if self.player.speed_boost_timer > 0:
            glColor3f(0.0, 1.0, 0.0)
            glRasterPos2f(10, 110)
            for char in f"SPEED BOOST: {self.player.speed_boost_timer:.1f}s":
                glutBitmapCharacter(GLUT_BITMAP_HELVETICA_18, ord(char))
        
        glEnable(GL_DEPTH_TEST)
        glEnable(GL_LIGHTING)
        
        # Restore 3D projection
        glPopMatrix()
        glMatrixMode(GL_PROJECTION)
        glPopMatrix()
        glMatrixMode(GL_MODELVIEW)
        
    def draw(self):
        glClear(GL_COLOR_BUFFER_BIT | GL_DEPTH_BUFFER_BIT)
        
        self.setup_3d_projection()
        self.setup_camera()
        self.setup_lighting()
        
        # Draw 3D scene
        self.draw_ground()
        
        # Draw game objects
        self.player.draw()
        
        for enemy in self.enemies:
            enemy.draw()
            
        for bullet in self.bullets:
            bullet.draw()
            
        for powerup in self.powerups:
            powerup.draw()
            
        # Draw HUD on top
        self.draw_hud_2d()
        
        glutSwapBuffers()
        
    def keyboard(self, key, x, y):
        if key == b'p' or key == b'P':
            if self.state == STATE_PLAYING:
                self.state = STATE_PAUSED
            elif self.state == STATE_PAUSED:
                self.state = STATE_PLAYING
        elif key == b'r' or key == b'R':
            self.reset()
            
    def special_key_press(self, key, x, y):
        self.keys[key] = True
        
    def special_key_release(self, key, x, y):
        self.keys[key] = False
        
    def reset(self):
        self.__init__()

# Global game instance
game = None

def display():
    game.draw()
    
def update():
    """Update function using idle callback with frame rate limiting"""
    current_time = time.time()
    
    # Only update if enough time has passed (frame rate limiting)
    if current_time - game.last_frame_time >= FRAME_TIME:
        game.update()
        glutPostRedisplay()
        game.last_frame_time = current_time
    
def keyboard(key, x, y):
    game.keyboard(key, x, y)
    
def special_key_press(key, x, y):
    game.special_key_press(key, x, y)
    
def special_key_release(key, x, y):
    game.special_key_release(key, x, y)
    
def main():
    global game
    
    glutInit()
    glutInitDisplayMode(GLUT_DOUBLE | GLUT_RGB | GLUT_DEPTH)
    glutInitWindowSize(WINDOW_WIDTH, WINDOW_HEIGHT)
    glutCreateWindow(b"SkyStrike 3D")
    
    glClearColor(0.5, 0.7, 0.9, 1.0)  # Sky blue background
    glEnable(GL_DEPTH_TEST)
    
    game = Game()
    
    glutDisplayFunc(display)
    glutKeyboardFunc(keyboard)
    glutSpecialFunc(special_key_press)
    glutSpecialUpFunc(special_key_release)
    glutIdleFunc(update)  # Use idle function instead of timer function
    
    glutMainLoop()


main()