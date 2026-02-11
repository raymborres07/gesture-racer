import cv2
import mediapipe as mp
import pygame
import math
import random
import numpy as np

# --- CONFIGURATION ---
WIDTH, HEIGHT = 800, 600
CAR_SPEED = 7
OBSTACLE_SPEED = 10
OBSTACLE_FREQ = 25
ROAD_WIDTH = 400
LANE_MARKER_SPEED = 10

# Webcam Window Size (Picture-in-Picture)
CAM_W, CAM_H = 240, 180 

# Colors
GRAY = (50, 50, 50)
WHITE = (255, 255, 255)
RED = (200, 0, 0)
GREEN = (0, 200, 0)
YELLOW = (255, 200, 0)
BLUE = (50, 50, 255)

# --- 1. COMPUTER VISION SETUP ---
mp_hands = mp.solutions.hands
hands = mp_hands.Hands(min_detection_confidence=0.7, min_tracking_confidence=0.5)
cap = cv2.VideoCapture(0)

def process_webcam(frame):
    """Detects hands, calculates angle, and prepares image for Pygame."""
    # 1. Convert to RGB for MediaPipe
    rgb_frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
    results = hands.process(rgb_frame)
    angle = 0.0
    
    # 2. Calculate Steering Angle
    if results.multi_hand_landmarks and len(results.multi_hand_landmarks) == 2:
        h1 = results.multi_hand_landmarks[0].landmark[0] 
        h2 = results.multi_hand_landmarks[1].landmark[0]
        
        dy = h1.y - h2.y
        dx = h1.x - h2.x
        angle = math.degrees(math.atan2(dy, dx))
        
        # Draw skeleton on the frame for feedback
        h, w, c = frame.shape
        cv2.line(frame, (int(h1.x*w), int(h1.y*h)), (int(h2.x*w), int(h2.y*h)), (0, 255, 0), 3)

    # 3. Prepare Frame for Pygame (BGR -> RGB -> Rotate -> Surface)
    # Resize to mini-map size
    mini_frame = cv2.resize(frame, (CAM_W, CAM_H))
    mini_frame = cv2.cvtColor(mini_frame, cv2.COLOR_BGR2RGB)
    # Pygame images are rotated 90 degrees compared to OpenCV usually, 
    # but `image.frombuffer` handles it if we format it right.
    # We transpose axes to make it compatible with Pygame surface
    mini_frame = np.rot90(mini_frame) 
    mini_frame = np.flipud(mini_frame) # Fix mirroring vertical
    
    surface = pygame.surfarray.make_surface(mini_frame)
    
    return angle, surface

# --- 2. GAME CLASSES ---
class Player(pygame.sprite.Sprite):
    def __init__(self):
        super().__init__()
        self.image = pygame.Surface((50, 90))
        self.image.fill(RED)
        pygame.draw.rect(self.image, YELLOW, (5, 0, 10, 15))
        pygame.draw.rect(self.image, YELLOW, (35, 0, 10, 15))
        self.rect = self.image.get_rect()
        self.rect.center = (WIDTH // 2, HEIGHT - 100)
        self.angle = 0

    def update(self, steering_input):
        self.angle = max(-45, min(45, steering_input))
        self.rect.x += int(self.angle / 3)

        # Keep on road
        road_left = (WIDTH - ROAD_WIDTH) // 2
        road_right = road_left + ROAD_WIDTH
        if self.rect.left < road_left: self.rect.left = road_left
        if self.rect.right > road_right: self.rect.right = road_right

class Obstacle(pygame.sprite.Sprite):
    def __init__(self):
        super().__init__()
        self.image = pygame.Surface((50, 50))
        self.image.fill(BLUE)
        self.rect = self.image.get_rect()
        road_left = (WIDTH - ROAD_WIDTH) // 2
        self.rect.x = random.randint(road_left, road_left + ROAD_WIDTH - 50)
        self.rect.y = -50 

    def update(self):
        self.rect.y += OBSTACLE_SPEED
        if self.rect.y > HEIGHT:
            self.kill()

# --- 3. MAIN GAME LOOP ---
pygame.init()
screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("CV Gesture Racer 🏎️")
clock = pygame.time.Clock()
font = pygame.font.SysFont("Arial", 30)

all_sprites = pygame.sprite.Group()
obstacles = pygame.sprite.Group()
player = Player()
all_sprites.add(player)

running = True
game_over = False
score = 0
lane_marker_y = 0

print("🏎️ GO! Hands up!")

while running:
    # --- A. INPUT & CV PROCESSING ---
    ret, frame = cap.read()
    if not ret: break
    frame = cv2.flip(frame, 1) # Mirror view
    
    # Get control signal AND the image surface
    steering_angle, cam_surface = process_webcam(frame)

    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False
            
        if event.type == pygame.KEYDOWN and game_over:
            if event.key == pygame.K_r: # Restart
                game_over = False
                score = 0
                
                # FIX: Kill every obstacle individually to remove from ALL groups
                for obs in obstacles:
                    obs.kill()
                
                player.rect.center = (WIDTH // 2, HEIGHT - 100)

    if not game_over:
        player.update(steering_angle)
        
        # Spawn
        if random.randint(1, OBSTACLE_FREQ) == 1:
            obs = Obstacle()
            all_sprites.add(obs)
            obstacles.add(obs)
        
        obstacles.update()
        
        # Collision
        if pygame.sprite.spritecollide(player, obstacles, False):
            game_over = True

        lane_marker_y += LANE_MARKER_SPEED
        if lane_marker_y > 40: lane_marker_y = 0
        score += 1

    # --- B. DRAWING ---
    screen.fill(GREEN) 
    
    # Road
    road_left = (WIDTH - ROAD_WIDTH) // 2
    pygame.draw.rect(screen, GRAY, (road_left, 0, ROAD_WIDTH, HEIGHT))
    
    # Lanes
    for i in range(-1, HEIGHT // 40 + 1):
        pygame.draw.rect(screen, WHITE, (WIDTH//2 - 5, i*40 + lane_marker_y, 10, 20))
    
    all_sprites.draw(screen)

    # --- C. DRAW WEBCAM FEED (PIP) ---
    # Draw a white border for the camera
    pygame.draw.rect(screen, WHITE, (WIDTH - CAM_W - 10, 10, CAM_W + 4, CAM_H + 4), 2)
    # Blit the camera surface
    screen.blit(cam_surface, (WIDTH - CAM_W - 8, 12))

    # UI Text
    score_text = font.render(f"Score: {score}", True, WHITE)
    screen.blit(score_text, (10, 10))

    if game_over:
        # Dark overlay
        s = pygame.Surface((WIDTH, HEIGHT))
        s.set_alpha(128)
        s.fill((0,0,0))
        screen.blit(s, (0,0))
        
        over_text = font.render("CRASHED! Press 'R' to Restart", True, RED)
        screen.blit(over_text, (WIDTH//2 - 180, HEIGHT//2))

    pygame.display.flip()
    clock.tick(60)

cap.release()
pygame.quit()