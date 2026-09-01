import cv2
import numpy as np
import time
import random
from ultralytics import YOLO

# --- CONFIGURATION ---
MODEL_PATH = 'best.pt'  # Make sure this file exists
WINDOW_NAME = 'McQueen Lane Dodger'
SCREEN_WIDTH = 640
SCREEN_HEIGHT = 480
Y = SCREEN_HEIGHT - 80  # Car position near bottom
SIZE = 30

# CLASS NAMES (MUST MATCH YOUR YOLO classes.txt)
CLASS_OPEN_PALM = 0
CLASS_PEACE = 1

# Colors
COLOR_LINE = (0, 255, 255)  # Yellow dotted lines
COLOR_MCQUEEN = (0, 0, 255)  # Red
COLOR_OBSTACLE = (80, 60, 40)  # Brown
COLOR_POWERUP = (0, 215, 255)  # Yellow
COLOR_TEXT = (255, 255, 255)  # White

# --- UTILITY FUNCTIONS ---
def draw_dotted_line(img, pt1, pt2, color, thickness=1, gap=10):
    """Draws a dotted/dashed line on an image between pt1 and pt2."""
    dist = np.linalg.norm(np.array(pt1) - np.array(pt2))
    pts_num = int(dist / gap)
    x_vals = np.linspace(pt1[0], pt2[0], pts_num)
    y_vals = np.linspace(pt1[1], pt2[1], pts_num)
    
    for i in range(pts_num - 1):
        if i % 2 == 0:
            start = (int(x_vals[i]), int(y_vals[i]))
            end = (int(x_vals[i + 1]), int(y_vals[i + 1]))
            cv2.line(img, start, end, color, thickness)

def draw_track(img, n_lane):
    """Draw the track with dotted lane lines."""
    lane_size = SCREEN_WIDTH / n_lane
    # REMOVED: img[:, :] = (50, 50, 50)  # We will draw on top of the camera feed now!
    
    for i in range(1, n_lane):
        x_pos = int(i * lane_size)
        draw_dotted_line(img, (x_pos, 0), (x_pos, SCREEN_HEIGHT), COLOR_LINE)

def get_lane(x_position, n_lanes):
    """Convert x position to lane index."""
    if x_position < 0:
        x_position = 0
    if x_position >= SCREEN_WIDTH:
        x_position = SCREEN_WIDTH - 1
    
    lane_width = SCREEN_WIDTH / n_lanes
    lane_index = int(x_position / lane_width)
    
    if lane_index >= n_lanes:
        lane_index = n_lanes - 1
    
    return lane_index

def get_center(lane_index, n_lanes):
    """Get the center x position of a lane."""
    lane_size = SCREEN_WIDTH / n_lanes
    return int(lane_index * lane_size + (lane_size / 2))

def draw_triangle_car(img, car_x, Y, SIZE):
    """Draw McQueen as a triangle."""
    p1 = (int(car_x - (SIZE/2)), int(Y))  # bottom left
    p2 = (int(car_x + (SIZE/2)), int(Y))  # bottom right
    p3 = (int(car_x), int(Y - SIZE))      # top
    
    cv2.line(img, p1, p2, COLOR_MCQUEEN, 3)
    cv2.line(img, p2, p3, COLOR_MCQUEEN, 3)
    cv2.line(img, p1, p3, COLOR_MCQUEEN, 3)

def spawn_item(items, n_lanes):
    """Spawn an obstacle or powerup."""
    lane = random.randint(0, n_lanes - 1)
    kind = random.choices(["obstacle", "nitro"], weights=[70, 30])[0]
    items.append({"lane": lane, "kind": kind, "y": 0.0, "active": True})

def update_items(items, scroll_speed, dt):
    """Move items down the screen."""
    for item in items:
        item["y"] += scroll_speed * dt
    items[:] = [i for i in items if i["y"] < SCREEN_HEIGHT + 50 and i["active"]]

def draw_items(img, items, n_lanes):
    """Draw obstacles and powerups."""
    for item in items:
        x = get_center(item["lane"], n_lanes)
        y = int(item["y"])
        if item["kind"] == "obstacle":
            cv2.circle(img, (x, y), 20, COLOR_OBSTACLE, -1)
        else:
            cv2.circle(img, (x, y), 18, COLOR_POWERUP, -1)
            cv2.putText(img, "N", (x - 8, y + 6), 
                       cv2.FONT_HERSHEY_SIMPLEX, 0.6, (0, 0, 0), 2)

def draw_status(img, state):
    """Draw game status (lives, nitro, boost)."""
    cv2.putText(img, f"Lives: {state['lives']}", (10, 30),
                cv2.FONT_HERSHEY_SIMPLEX, 0.8, COLOR_TEXT, 2)
    cv2.putText(img, f"Nitro: {state['nitro']}", (10, 60),
                cv2.FONT_HERSHEY_SIMPLEX, 0.8, COLOR_POWERUP, 2)
    
    if state.get('boost_active', False):
        cv2.putText(img, "BOOST!", (10, 90),
                    cv2.FONT_HERSHEY_SIMPLEX, 0.8, (0, 255, 0), 3)

def resolve_collisions(items, car_lane, state):
    """Check collisions between car and items."""
    HIT_RADIUS = 40
    for item in items:
        if not item["active"]:
            continue
        if item["lane"] == car_lane and abs(item["y"] - Y) < HIT_RADIUS:
            if item["kind"] == "obstacle":
                state["lives"] -= 1
                if state["lives"] == 0:
                    print("GAME OVER!")
            else:
                state["nitro"] += 1
            item["active"] = False

def get_hand_position(frame, model):
    """Detects hands and returns the palm x position and peace sign detection."""
    results = model(frame, conf=0.5, verbose=False)
    
    palm_x = None
    is_peace = False
    
    if len(results) > 0 and results[0].boxes is not None:
        boxes = results[0].boxes
        class_ids = boxes.cls.cpu().numpy().astype(int)
        xy_centers = boxes.xywh.cpu().numpy()
        
        for i, class_id in enumerate(class_ids):
            x_center = xy_centers[i][0]
            
            if class_id == CLASS_OPEN_PALM:
                palm_x = x_center
            elif class_id == CLASS_PEACE:
                is_peace = True
    
    return palm_x, is_peace

def handle_boost(state, peace_detected, prev_peace):
    """Handle nitro boost activation."""
    if peace_detected and not prev_peace:  # Rising edge detection
        if state["nitro"] > 0:
            state["nitro"] -= 1
            state["boost_active"] = True
            state["boost_start_time"] = time.time()
            print("KACHOW! Boost activated!")
        else:
            print("Peace sign detected but no nitro available!")
    
    # Check if boost should end
    if state.get("boost_active", False):
        if time.time() - state.get("boost_start_time", 0) > 2.0:  # 2 second boost
            state["boost_active"] = False
            print("Boost ended!")
    
    return peace_detected  # Return current peace detection for next frame

def game_loop():
    """Main game loop."""
    # --- Initialize ---
    n_lanes = int(input("Enter number of lanes (3-5): ") or "3")
    n_lanes = max(3, min(5, n_lanes))  # Clamp between 3-5
    
    # Open webcam
    cap = cv2.VideoCapture(0)
    if not cap.isOpened():
        print("ERROR: Could not open webcam!")
        return
    
    print("Webcam connected successfully! Press 'q' to quit.")
    
    # Load YOLO model
    try:
        model = YOLO(MODEL_PATH)
    except:
        print(f"ERROR: Could not load model from '{MODEL_PATH}'")
        print("Make sure 'best.pt' exists in the current directory")
        cap.release()
        return
    
    # Game state
    lane = 1  # Start in middle lane
    items = []
    state = {
        "lives": 3,
        "nitro": 0,
        "boost_active": False,
        "boost_start_time": 0
    }
    
    # Game parameters
    scroll_speed = 150.0
    spawn_interval = 1.2
    spawn_timer = 0.0
    prev_peace = False
    prev_time = time.time()
    car_x = get_center(lane, n_lanes)
    
    print("\n=== McQueen Lane Dodger ===")
    print(f"Lanes: {n_lanes}")
    print("Controls: Move hand left/right to steer")
    print("Peace sign = Activate boost (uses nitro)")
    print("Press 'q' to quit")
    print("===========================\n")
    
    while True:
        ret, frame = cap.read()
        if not ret:
            break
        
        frame = cv2.flip(frame, 1)  # Mirror effect
        frame = cv2.resize(frame, (SCREEN_WIDTH, SCREEN_HEIGHT))
        
        # Calculate delta time
        now = time.time()
        dt = now - prev_time
        prev_time = now
        
        # --- Create the canvas (Overlay the camera feed) ---
        # CRITICAL FIX: We use the frame as the background instead of a black box!
        img = frame.copy() # Copy the webcam image to draw on top of
        draw_track(img, n_lanes) # Draw the yellow lines ON TOP of your hand
        
        # --- Hand detection ---
        palm_x, is_peace = get_hand_position(frame, model)
        
        # Update car position based on hand
        if palm_x is not None:
            # Convert camera coordinates to game coordinates
            # Map palm_x (0 to SCREEN_WIDTH) to lane index
            new_lane = get_lane(palm_x, n_lanes)
            lane = new_lane
            car_x = get_center(lane, n_lanes)
        
        # --- Boost handling ---
        prev_peace = handle_boost(state, is_peace, prev_peace)
        
        # --- Spawn items ---
        spawn_timer += dt
        if spawn_timer >= spawn_interval:
            spawn_timer = 0.0
            spawn_item(items, n_lanes)
        
        # --- Update game objects ---
        current_speed = scroll_speed * (2.0 if state.get("boost_active", False) else 1.0)
        update_items(items, current_speed, dt)
        resolve_collisions(items, lane, state)
        
        # --- Draw everything ---
        draw_items(img, items, n_lanes)
        draw_triangle_car(img, car_x, Y, SIZE)
        draw_status(img, state)
        
        # Game over check
        if state["lives"] <= 0:
            cv2.putText(img, "GAME OVER", (SCREEN_WIDTH//2 - 100, SCREEN_HEIGHT//2),
                        cv2.FONT_HERSHEY_SIMPLEX, 1.5, (0, 0, 255), 4)
            cv2.putText(img, "Press 'r' to restart or 'q' to quit", 
                        (SCREEN_WIDTH//2 - 150, SCREEN_HEIGHT//2 + 50),
                        cv2.FONT_HERSHEY_SIMPLEX, 0.7, COLOR_TEXT, 2)
            cv2.imshow(WINDOW_NAME, img)
            
            key = cv2.waitKey(0) & 0xFF
            if key == ord('r'):
                # Reset game
                state["lives"] = 3
                state["nitro"] = 0
                state["boost_active"] = False
                items = []
                lane = 1
                continue
            else:
                break
        
        # --- Display ---
        cv2.imshow(WINDOW_NAME, img)
        
        # Keyboard controls (for testing without camera)
        key = cv2.waitKey(1) & 0xFF
        if key == ord('q'):
            break
        elif key == ord('a') or key == ord('A'):
            lane = max(0, lane - 1)
        elif key == ord('d') or key == ord('D'):
            lane = min(n_lanes - 1, lane + 1)
            car_x = get_center(lane, n_lanes)
    
    cap.release()
    cv2.destroyAllWindows()

if __name__ == "__main__":
    game_loop()