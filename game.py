import cv2
import numpy as np
import time
from ultralytics import YOLO

# --- CONFIGURATION ---
MODEL_PATH = 'best.pt'
WINDOW_NAME = 'McQueen Lane Dodger'
SCREEN_WIDTH = 1280
SCREEN_HEIGHT = 720
Lane_WIDTH = SCREEN_WIDTH // 3

# Colors
COLOR_LINE = (100, 100, 100)
COLOR_MCQUEEN = (200, 50, 50)
COLOR_OBSTACLE = (0, 0, 255)
COLOR_POWERUP = (0, 255, 0)
COLOR_TEXT = (255, 255, 255)

# --- CLASS NAMES (MUST MATCH YOUR YOLO classes.txt) ---
CLASS_OPEN_PALM = 0
CLASS_PEACE = 1

class Game:
    def __init__(self):
        self.cap = cv2.VideoCapture(0)
        if not self.cap.isOpened():
            print("ERROR: Could not open webcam. Please make sure it is connected and not used by another app.")
            exit()
        else:
            print("Webcam connected successfully! Press 'q' to quit.")
            
        self.model = YOLO(MODEL_PATH)
        # self.model.fuse() # Optimize for real-time
        
        # Game State
        self.mcqueen_x = SCREEN_WIDTH // 2
        self.score = 0
        self.start_time = time.time()
        self.obstacles = []
        self.powerups = []
        self.boost_active = False
        self.boost_end_time = 0
        self.spawn_timer = 0
        
        # Game Loop
        self.run()

    def get_hand_position(self, frame):
        """Detects hands and returns the x position of the palm (or None)."""
        results = self.model(frame, conf=0.5, verbose=False)
        
        palm_x = None
        is_peace = False
        
        if len(results) > 0 and results[0].boxes is not None:
            boxes = results[0].boxes
            class_ids = boxes.cls.cpu().numpy().astype(int)
            xy_centers = boxes.xywh.cpu().numpy() # x_center, y_center, width, height
            
            for i, class_id in enumerate(class_ids):
                x_center = xy_centers[i][0]
                
                if class_id == CLASS_OPEN_PALM:
                    palm_x = x_center  # Take the last palm detected
                elif class_id == CLASS_PEACE:
                    is_peace = True
        
        return palm_x, is_peace

    def spawn_objects(self):
        """Randomly spawns obstacles and powerups."""
        self.spawn_timer += 1
        if self.spawn_timer > 50: # Adjust for speed
            self.spawn_timer = 0
            lane = np.random.randint(0, 3)
            x_center = lane * Lane_WIDTH + Lane_WIDTH // 2
            
            # 20% chance of powerup, 80% chance of obstacle
            if np.random.rand() < 0.2:
                self.powerups.append({'x': x_center, 'y': -50, 'type': 'boost'})
            else:
                self.obstacles.append({'x': x_center, 'y': -50})

    def update_objects(self, dt):
        """Moves obstacles down, checks collisions, and handles boost."""
        speed = 5
        if self.boost_active:
            speed = 10 # Faster screen scroll during boost
        
        # Move obstacles
        for obs in self.obstacles:
            obs['y'] += speed * dt * 10
            
        # Move powerups
        for pow in self.powerups:
            pow['y'] += speed * dt * 10

        # Collision Detection
        player_rect = (self.mcqueen_x - 30, SCREEN_HEIGHT - 100, 60, 60) # x, y, w, h
        
        # Check Obstacles
        for obs in self.obstacles[:]:
            if (player_rect[0] < obs['x'] < player_rect[0] + player_rect[2] and 
                player_rect[1] < obs['y'] < player_rect[1] + player_rect[3]):
                print("GAME OVER! Score:", self.score)
                self.reset_game()
                return
            
        # Check Power-ups
        for pow in self.powerups[:]:
            if (player_rect[0] < pow['x'] < player_rect[0] + player_rect[2] and 
                player_rect[1] < pow['y'] < player_rect[1] + player_rect[3]):
                self.boost_active = True
                self.boost_end_time = time.time() + 5.0 # 5 second boost
                self.powerups.remove(pow)

        # Clean up objects off screen
        self.obstacles = [obs for obs in self.obstacles if obs['y'] < SCREEN_HEIGHT]
        self.powerups = [pow for pow in self.powerups if pow['y'] < SCREEN_HEIGHT]
        
        # Boost timer
        if self.boost_active and time.time() > self.boost_end_time:
            self.boost_active = False

    def reset_game(self):
        self.score = 0
        self.obstacles = []
        self.powerups = []
        self.boost_active = False
        self.start_time = time.time()

    def render(self, frame):
        """Draws the game board and character on the frame."""
        h, w, _ = frame.shape
        
        # Draw 3 lane lines
        for i in range(1, 3):
            x = i * Lane_WIDTH
            cv2.line(frame, (x, 0), (x, h), COLOR_LINE, 2)
            
        # Draw McQueen
        cv2.rectangle(frame, (self.mcqueen_x - 30, SCREEN_HEIGHT - 100), 
                      (self.mcqueen_x + 30, SCREEN_HEIGHT - 40), COLOR_MCQUEEN, -1)
        cv2.putText(frame, "MCQUEEN", (self.mcqueen_x - 40, SCREEN_HEIGHT - 110), 
                    cv2.FONT_HERSHEY_SIMPLEX, 0.5, COLOR_TEXT, 2)
        
        # Draw Obstacles
        for obs in self.obstacles:
            cv2.rectangle(frame, (obs['x'] - 30, obs['y'] - 30), 
                          (obs['x'] + 30, obs['y'] + 30), COLOR_OBSTACLE, -1)
            
        # Draw Power-ups
        for pow in self.powerups:
            cv2.circle(frame, (pow['x'], pow['y']), 30, COLOR_POWERUP, 2)
            cv2.putText(frame, "KACHOW", (pow['x'] - 40, pow['y']), 
                        cv2.FONT_HERSHEY_SIMPLEX, 0.5, COLOR_POWERUP, 2)
            
        # Score & Boost
        cv2.putText(frame, f"Score: {self.score}", (10, 30), 
                    cv2.FONT_HERSHEY_SIMPLEX, 1, COLOR_TEXT, 2)
                    
        if self.boost_active:
            cv2.putText(frame, "BOOST!", (10, 70), 
                        cv2.FONT_HERSHEY_SIMPLEX, 1, COLOR_POWERUP, 3)

    def run(self):
        while True:
            ret, frame = self.cap.read()
            if not ret:
                break
                
            # Mirror the frame so it feels like a mirror
            frame = cv2.flip(frame, 1)
            
            # Resize frame to our game size
            frame = cv2.resize(frame, (SCREEN_WIDTH, SCREEN_HEIGHT))
            
            # 1. Detect hands
            palm_x, is_peace = self.get_hand_position(frame)
            
            # 2. Update McQueen's position
            if palm_x is not None:
                # Map the hand's X position to the screen width
                self.mcqueen_x = int(palm_x)
                
            # 3. Trigger Boost
            if is_peace and not self.boost_active:
                self.boost_active = True
                self.boost_end_time = time.time() + 5.0
                
            # 4. Update game time, score, and objects
            dt = 1.0
            self.score += dt * 10
            self.spawn_objects()
            self.update_objects(dt)
            
            # 5. Draw everything
            self.render(frame)
            
            # 6. Show the frame
            cv2.imshow(WINDOW_NAME, frame)
            
            if cv2.waitKey(1) & 0xFF == ord('q'):
                break
                
        self.cap.release()
        cv2.destroyAllWindows()

if __name__ == "__main__":
    game = Game()