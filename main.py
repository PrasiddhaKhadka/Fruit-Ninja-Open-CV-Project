import numpy as np
import cv2
import random
import time
from collections import deque

# ---------- HSV range for GREEN color ----------
# Adjusted for green marker/object
Lower_hsv = np.array([40, 50, 50])
Upper_hsv = np.array([80, 255, 255])

# ---------- Game Settings ----------
SCREEN_WIDTH = 1280
SCREEN_HEIGHT = 720
FPS = 60

# ---------- Smoothing Settings ----------
brush_thickness = 5
smoothing_window = 5

# ---------- Game Variables ----------
score = 0
lives = 3
combo = 0
max_combo = 0
game_state = "MENU"  # MENU, COUNTDOWN, PLAYING, GAME_OVER
spawn_timer = 0
spawn_rate = 60  # frames between spawns
difficulty_timer = 0
level = 1
score_threshold = 25  # Score needed for next level
base_speed_min = 3
base_speed_max = 7
speed_multiplier = 1.0
fruits_per_spawn = 1  # Number of fruits to spawn at once

# Countdown variables
countdown_value = 3
countdown_timer = 0
countdown_start = False

# Player snapshot
player_snapshot = None
snapshot_taken = False

# ---------- Trail for slash effect ----------
trail_points = deque(maxlen=30)
smoothed_trail = deque(maxlen=30)

# ---------- Kalman Filter for smoother tracking ----------
class KalmanFilter:
    def __init__(self):
        self.kalman = cv2.KalmanFilter(4, 2)
        self.kalman.measurementMatrix = np.array([[1, 0, 0, 0],
                                                   [0, 1, 0, 0]], np.float32)
        self.kalman.transitionMatrix = np.array([[1, 0, 1, 0],
                                                  [0, 1, 0, 1],
                                                  [0, 0, 1, 0],
                                                  [0, 0, 0, 1]], np.float32)
        self.kalman.processNoiseCov = np.eye(4, dtype=np.float32) * 0.03
        self.prediction = np.zeros((2, 1), np.float32)
        
    def update(self, x, y):
        measurement = np.array([[np.float32(x)], [np.float32(y)]])
        self.kalman.correct(measurement)
        prediction = self.kalman.predict()
        return int(prediction[0]), int(prediction[1])

kalman_filter = KalmanFilter()

# ---------- Smoothing function ----------
def smooth_points(points, window_size=5):
    """Apply moving average smoothing to points"""
    if len(points) < window_size:
        return list(points)
    
    smoothed = []
    points_list = list(points)
    
    for i in range(len(points_list)):
        if points_list[i] is None:
            smoothed.append(None)
            continue
            
        start_idx = max(0, i - window_size // 2)
        end_idx = min(len(points_list), i + window_size // 2 + 1)
        
        valid_points = [p for p in points_list[start_idx:end_idx] if p is not None]
        
        if valid_points:
            avg_x = sum(p[0] for p in valid_points) / len(valid_points)
            avg_y = sum(p[1] for p in valid_points) / len(valid_points)
            smoothed.append((int(avg_x), int(avg_y)))
        else:
            smoothed.append(points_list[i])
    
    return smoothed

def interpolate_points(p1, p2, num_points=5):
    """Interpolate points between p1 and p2 for smoother lines"""
    if p1 is None or p2 is None:
        return []
    
    x_vals = np.linspace(p1[0], p2[0], num_points)
    y_vals = np.linspace(p1[1], p2[1], num_points)
    
    return [(int(x), int(y)) for x, y in zip(x_vals, y_vals)]

# ---------- Trackbar callback ----------
def on_thickness_change(val):
    global brush_thickness
    brush_thickness = max(1, val)

def on_smoothing_change(val):
    global smoothing_window
    smoothing_window = max(1, val)

# ---------- Fruit/Object Class ----------
class FallingObject:
    def __init__(self, speed_multiplier=1.0, bomb_chance_increase=0, x_offset=0):
        # Add offset to x position for simultaneous spawns
        base_x = random.randint(150, SCREEN_WIDTH - 150)
        self.x = max(100, min(SCREEN_WIDTH - 100, base_x + x_offset))
        self.y = -50
        # Speed increases with multiplier
        base_speed = random.uniform(base_speed_min, base_speed_max)
        self.speed = base_speed * speed_multiplier
        self.size = random.randint(40, 70)
        self.slashed = False
        self.rotation = random.randint(0, 360)
        
        # Different object types - bomb chance increases with level
        bomb_weight = min(10 + bomb_chance_increase, 25)  # Cap at 25%
        fruit_weight = (100 - bomb_weight) / 3
        
        obj_type = random.choices(
            ['apple', 'orange', 'watermelon', 'bomb'],
            weights=[fruit_weight, fruit_weight, fruit_weight, bomb_weight]
        )[0]
        
        self.type = obj_type
        
        if obj_type == 'apple':
            self.color = (0, 0, 255)  # Red
            self.points = 10
        elif obj_type == 'orange':
            self.color = (0, 165, 255)  # Orange
            self.points = 15
        elif obj_type == 'watermelon':
            self.color = (0, 255, 0)  # Green
            self.points = 25
        elif obj_type == 'bomb':
            self.color = (40, 40, 40)  # Dark gray
            self.points = -50
    
    def update(self):
        self.y += self.speed
        self.rotation += 2
    
    def draw_apple(self, frame, x, y, size):
        """Draw a realistic apple"""
        # Main apple body
        cv2.ellipse(frame, (x, y), (size, int(size*1.1)), 0, 0, 360, (0, 0, 200), -1)
        cv2.ellipse(frame, (x, y), (size, int(size*1.1)), 0, 0, 360, (0, 0, 255), -1)
        
        # Highlight
        cv2.ellipse(frame, (x - size//3, y - size//3), 
                   (size//3, size//4), 45, 0, 180, (100, 100, 255), -1)
        
        # Stem
        pts = np.array([[x-3, y-size], [x-3, y-size-15], 
                       [x+3, y-size-15], [x+3, y-size]], np.int32)
        cv2.fillPoly(frame, [pts], (0, 100, 0))
        
        # Leaf
        leaf_pts = np.array([[x+3, y-size-10], [x+15, y-size-15], 
                            [x+10, y-size-5]], np.int32)
        cv2.fillPoly(frame, [leaf_pts], (0, 200, 0))
    
    def draw_orange(self, frame, x, y, size):
        """Draw a realistic orange"""
        # Main orange body
        cv2.circle(frame, (x, y), size, (0, 140, 255), -1)
        
        # Texture dots
        np.random.seed(int(self.x + self.y))
        for i in range(15):
            dot_x = x + random.randint(-size+10, size-10)
            dot_y = y + random.randint(-size+10, size-10)
            if np.sqrt((dot_x-x)**2 + (dot_y-y)**2) < size-5:
                cv2.circle(frame, (dot_x, dot_y), 2, (0, 120, 220), -1)
        
        # Highlight
        cv2.circle(frame, (x - size//3, y - size//3), size//4, (100, 200, 255), -1)
        
        # Small stem
        cv2.circle(frame, (x, y-size), 5, (0, 100, 0), -1)
    
    def draw_watermelon(self, frame, x, y, size):
        """Draw a watermelon slice"""
        # Red inner part
        pts = np.array([[x-size, y], [x+size, y], [x, y-int(size*1.5)]], np.int32)
        cv2.fillPoly(frame, [pts], (0, 0, 200))
        
        # White rind
        cv2.ellipse(frame, (x, y), (size, int(size//6)), 0, 0, 180, (240, 240, 240), -1)
        
        # Green outer rind
        cv2.ellipse(frame, (x, y), (size+5, int(size//6)+5), 0, 0, 180, (0, 150, 0), -1)
        cv2.ellipse(frame, (x, y), (size, int(size//6)), 0, 0, 180, (240, 240, 240), -1)
        
        # Red part again on top
        cv2.fillPoly(frame, [pts], (0, 0, 200))
        
        # Seeds
        np.random.seed(int(self.x + self.y))
        for i in range(8):
            seed_x = x + random.randint(-size+15, size-15)
            seed_y = y - random.randint(10, int(size*1.2))
            cv2.ellipse(frame, (seed_x, seed_y), (4, 6), random.randint(0, 360), 
                       0, 360, (0, 0, 0), -1)
        
        # Highlight
        cv2.circle(frame, (x - size//4, y - size//2), size//5, (100, 100, 255), -1)
    
    def draw_bomb(self, frame, x, y, size):
        """Draw a cartoon bomb"""
        # Main bomb body (black sphere)
        cv2.circle(frame, (x, y), size, (30, 30, 30), -1)
        
        # Shine/highlight
        cv2.circle(frame, (x - size//3, y - size//3), size//4, (100, 100, 100), -1)
        
        # Fuse
        fuse_pts = []
        for i in range(15):
            angle = (i * 0.3) + (self.rotation * 0.02)
            fuse_x = int(x + (i * 2) * np.cos(angle))
            fuse_y = int(y - size - (i * 2) * np.sin(angle))
            fuse_pts.append((fuse_x, fuse_y))
        
        if len(fuse_pts) > 1:
            for i in range(len(fuse_pts)-1):
                cv2.line(frame, fuse_pts[i], fuse_pts[i+1], (0, 100, 200), 4)
        
        # Spark at end of fuse (animated)
        spark_size = int(5 + 3 * np.sin(self.rotation * 0.1))
        if len(fuse_pts) > 0:
            cv2.circle(frame, fuse_pts[-1], spark_size, (0, 150, 255), -1)
            cv2.circle(frame, fuse_pts[-1], spark_size+3, (0, 200, 255), 2)
        
        # Danger symbol on bomb
        cv2.putText(frame, "!", (x-8, y+10), 
                   cv2.FONT_HERSHEY_SIMPLEX, 1.2, (0, 0, 255), 3)
        
    def draw(self, frame):
        if not self.slashed:
            x, y = int(self.x), int(self.y)
            
            if self.type == 'apple':
                self.draw_apple(frame, x, y, self.size)
            elif self.type == 'orange':
                self.draw_orange(frame, x, y, self.size)
            elif self.type == 'watermelon':
                self.draw_watermelon(frame, x, y, self.size)
            elif self.type == 'bomb':
                self.draw_bomb(frame, x, y, self.size)
    
    def check_collision(self, points):
        """Check if any trail point hits this object"""
        for point in points:
            if point is None:
                continue
            dist = np.sqrt((point[0] - self.x)**2 + (point[1] - self.y)**2)
            if dist < self.size + 10:  # Slightly larger hitbox for better gameplay
                return True
        return False

# ---------- Initialize objects list ----------
falling_objects = []

# ---------- Functions ----------
def reset_game():
    global score, lives, combo, max_combo, falling_objects, game_state
    global spawn_timer, difficulty_timer, spawn_rate, kalman_filter
    global level, score_threshold, speed_multiplier, fruits_per_spawn
    global countdown_value, countdown_timer, countdown_start
    score = 0
    lives = 3
    combo = 0
    max_combo = 0
    falling_objects = []
    spawn_timer = 0
    spawn_rate = 60
    difficulty_timer = 0
    level = 1
    score_threshold = 25
    speed_multiplier = 1.0
    fruits_per_spawn = 1
    countdown_value = 3
    countdown_timer = 0
    countdown_start = True
    game_state = "COUNTDOWN"
    kalman_filter = KalmanFilter()

def level_up():
    """Increase difficulty when leveling up"""
    global level, score_threshold, spawn_rate, speed_multiplier, fruits_per_spawn
    level += 1
    score_threshold += 25  # Every 25 points = new level
    spawn_rate = max(15, spawn_rate - 3)  # Spawn faster (min 15 frames)
    speed_multiplier += 0.20  # Fruits fall 20% faster each level
    
    # Increase number of simultaneous fruits every 2 levels
    if level % 2 == 0:
        fruits_per_spawn = min(5, fruits_per_spawn + 1)  # Max 5 at once
    
    # Visual feedback for level up
    return True

def draw_ui(frame):
    """Draw score, lives, combo, level, and player snapshot"""
    # Semi-transparent background for UI
    overlay = frame.copy()
    cv2.rectangle(overlay, (0, 0), (SCREEN_WIDTH, 90), (0, 0, 0), -1)
    cv2.addWeighted(overlay, 0.3, frame, 0.7, 0, frame)
    
    # Score
    cv2.putText(frame, f"Score: {score}", (20, 50), 
                cv2.FONT_HERSHEY_SIMPLEX, 1.2, (0, 255, 255), 3)
    
    # Level
    cv2.putText(frame, f"Level: {level}", (20, 85), 
                cv2.FONT_HERSHEY_SIMPLEX, 0.8, (0, 255, 150), 2)
    
    # Progress bar for next level
    progress = min(1.0, (score % score_threshold) / score_threshold)
    bar_width = 200
    bar_height = 10
    bar_x = 250
    bar_y = 75
    
    # Background bar
    cv2.rectangle(frame, (bar_x, bar_y), (bar_x + bar_width, bar_y + bar_height), 
                 (100, 100, 100), -1)
    # Progress bar
    cv2.rectangle(frame, (bar_x, bar_y), 
                 (bar_x + int(bar_width * progress), bar_y + bar_height), 
                 (0, 255, 150), -1)
    
    # Player snapshot with hearts (top right corner)
    if player_snapshot is not None:
        snapshot_size = 120
        snapshot_x = SCREEN_WIDTH - snapshot_size - 20
        snapshot_y = 10
        
        # Resize and place snapshot
        snapshot_resized = cv2.resize(player_snapshot, (snapshot_size, snapshot_size))
        
        # Create circular mask for snapshot
        mask = np.zeros((snapshot_size, snapshot_size), dtype=np.uint8)
        cv2.circle(mask, (snapshot_size//2, snapshot_size//2), snapshot_size//2, 255, -1)
        
        # Apply mask
        for c in range(3):
            frame[snapshot_y:snapshot_y+snapshot_size, snapshot_x:snapshot_x+snapshot_size, c] = \
                np.where(mask == 255, snapshot_resized[:, :, c], 
                        frame[snapshot_y:snapshot_y+snapshot_size, snapshot_x:snapshot_x+snapshot_size, c])
        
        # Border around snapshot
        cv2.circle(frame, (snapshot_x + snapshot_size//2, snapshot_y + snapshot_size//2), 
                  snapshot_size//2, (0, 255, 255), 3)
        
        # Lives (hearts) below snapshot
        heart_start_y = snapshot_y + snapshot_size + 20
        for i in range(3):
            heart_x = snapshot_x + 20 + i*35
            heart_y = heart_start_y
            
            # Filled hearts for remaining lives
            if i < lives:
                cv2.circle(frame, (heart_x-6, heart_y-4), 8, (0, 0, 255), -1)
                cv2.circle(frame, (heart_x+6, heart_y-4), 8, (0, 0, 255), -1)
                pts = np.array([[heart_x-14, heart_y], [heart_x, heart_y+12], 
                               [heart_x+14, heart_y]], np.int32)
                cv2.fillPoly(frame, [pts], (0, 0, 255))
            else:
                # Empty hearts for lost lives
                cv2.circle(frame, (heart_x-6, heart_y-4), 8, (100, 100, 100), 2)
                cv2.circle(frame, (heart_x+6, heart_y-4), 8, (100, 100, 100), 2)
                pts = np.array([[heart_x-14, heart_y], [heart_x, heart_y+12], 
                               [heart_x+14, heart_y]], np.int32)
                cv2.polylines(frame, [pts], True, (100, 100, 100), 2)
    
    # Combo with glow effect
    if combo > 1:
        combo_text = f"COMBO x{combo}!"
        text_size = cv2.getTextSize(combo_text, cv2.FONT_HERSHEY_SIMPLEX, 1.8, 4)[0]
        x_pos = SCREEN_WIDTH//2 - text_size[0]//2
        # Glow effect
        for offset in [(2,2), (-2,2), (2,-2), (-2,-2)]:
            cv2.putText(frame, combo_text, (x_pos+offset[0], 120+offset[1]),
                       cv2.FONT_HERSHEY_SIMPLEX, 1.8, (0, 200, 255), 2)
        # Main text
        cv2.putText(frame, combo_text, (x_pos, 120),
                   cv2.FONT_HERSHEY_SIMPLEX, 1.8, (0, 255, 255), 4)

def draw_menu(frame):
    """Draw main menu with snapshot instruction"""
    overlay = frame.copy()
    cv2.rectangle(overlay, (0, 0), (SCREEN_WIDTH, SCREEN_HEIGHT), (0, 0, 0), -1)
    cv2.addWeighted(overlay, 0.7, frame, 0.3, 0, frame)
    
    # Title with glow
    title = "AIR SLASH"
    text_size = cv2.getTextSize(title, cv2.FONT_HERSHEY_SIMPLEX, 3.5, 6)[0]
    x_pos = SCREEN_WIDTH//2 - text_size[0]//2
    # Glow
    for offset in [(3,3), (-3,3), (3,-3), (-3,-3)]:
        cv2.putText(frame, title, (x_pos+offset[0], 180+offset[1]),
                   cv2.FONT_HERSHEY_SIMPLEX, 3.5, (0, 150, 100), 4)
    cv2.putText(frame, title, (x_pos, 180),
               cv2.FONT_HERSHEY_SIMPLEX, 3.5, (0, 255, 150), 6)
    
    # Instructions
    if not snapshot_taken:
        instructions = [
            "STAND IN FRONT OF CAMERA",
            "Get ready for your photo!",
            "",
            "Wave green object to CAPTURE"
        ]
        
        y_pos = 320
        for i, line in enumerate(instructions):
            size = 1.2 if i == 0 else 0.9
            color = (0, 255, 255) if i == 0 else (255, 255, 255)
            text_size = cv2.getTextSize(line, cv2.FONT_HERSHEY_SIMPLEX, size, 2)[0]
            cv2.putText(frame, line,
                       (SCREEN_WIDTH//2 - text_size[0]//2, y_pos),
                       cv2.FONT_HERSHEY_SIMPLEX, size, color, 2)
            y_pos += 60 if i == 0 else 50
    else:
        instructions = [
            "Hold GREEN OBJECT to slash",
            "Slash fruits to score points",
            "Avoid BOMBS!",
            "Don't miss fruits!",
            "",
            "Wave green object to START"
        ]
        
        y_pos = 320
        for line in instructions:
            text_size = cv2.getTextSize(line, cv2.FONT_HERSHEY_SIMPLEX, 0.9, 2)[0]
            cv2.putText(frame, line,
                       (SCREEN_WIDTH//2 - text_size[0]//2, y_pos),
                       cv2.FONT_HERSHEY_SIMPLEX, 0.9, (255, 255, 255), 2)
            y_pos += 55

def draw_countdown(frame):
    """Draw countdown screen"""
    overlay = frame.copy()
    cv2.rectangle(overlay, (0, 0), (SCREEN_WIDTH, SCREEN_HEIGHT), (0, 0, 0), -1)
    cv2.addWeighted(overlay, 0.5, frame, 0.5, 0, frame)
    
    # Draw player snapshot during countdown
    if player_snapshot is not None:
        snapshot_size = 150
        snapshot_x = SCREEN_WIDTH - snapshot_size - 30
        snapshot_y = 20
        
        snapshot_resized = cv2.resize(player_snapshot, (snapshot_size, snapshot_size))
        
        # Circular mask
        mask = np.zeros((snapshot_size, snapshot_size), dtype=np.uint8)
        cv2.circle(mask, (snapshot_size//2, snapshot_size//2), snapshot_size//2, 255, -1)
        
        for c in range(3):
            frame[snapshot_y:snapshot_y+snapshot_size, snapshot_x:snapshot_x+snapshot_size, c] = \
                np.where(mask == 255, snapshot_resized[:, :, c], 
                        frame[snapshot_y:snapshot_y+snapshot_size, snapshot_x:snapshot_x+snapshot_size, c])
        
        cv2.circle(frame, (snapshot_x + snapshot_size//2, snapshot_y + snapshot_size//2), 
                  snapshot_size//2, (0, 255, 255), 4)
    
    # Get ready text
    ready_text = "GET READY!"
    text_size = cv2.getTextSize(ready_text, cv2.FONT_HERSHEY_SIMPLEX, 2, 4)[0]
    cv2.putText(frame, ready_text,
               (SCREEN_WIDTH//2 - text_size[0]//2, SCREEN_HEIGHT//2 - 100),
               cv2.FONT_HERSHEY_SIMPLEX, 2, (0, 255, 255), 4)
    
    # Countdown number with massive glow effect
    if countdown_value > 0:
        countdown_text = str(countdown_value)
        text_size = cv2.getTextSize(countdown_text, cv2.FONT_HERSHEY_SIMPLEX, 10, 15)[0]
        x_pos = SCREEN_WIDTH//2 - text_size[0]//2
        y_pos = SCREEN_HEIGHT//2 + 80
        
        # Massive glow
        for offset in [(10,10), (-10,10), (10,-10), (-10,-10), (0,10), (10,0), (-10,0), (0,-10)]:
            cv2.putText(frame, countdown_text, (x_pos+offset[0], y_pos+offset[1]),
                       cv2.FONT_HERSHEY_SIMPLEX, 10, (0, 200, 255), 10)
        # Main number
        cv2.putText(frame, countdown_text, (x_pos, y_pos),
                   cv2.FONT_HERSHEY_SIMPLEX, 10, (0, 255, 255), 15)
    else:
        go_text = "GO!"
        text_size = cv2.getTextSize(go_text, cv2.FONT_HERSHEY_SIMPLEX, 10, 15)[0]
        x_pos = SCREEN_WIDTH//2 - text_size[0]//2
        y_pos = SCREEN_HEIGHT//2 + 80
        
        # Glow effect
        for offset in [(10,10), (-10,10), (10,-10), (-10,-10)]:
            cv2.putText(frame, go_text, (x_pos+offset[0], y_pos+offset[1]),
                       cv2.FONT_HERSHEY_SIMPLEX, 10, (0, 255, 100), 10)
        cv2.putText(frame, go_text, (x_pos, y_pos),
                   cv2.FONT_HERSHEY_SIMPLEX, 10, (0, 255, 0), 15)

def draw_game_over(frame):
    """Draw game over screen"""
    overlay = frame.copy()
    cv2.rectangle(overlay, (0, 0), (SCREEN_WIDTH, SCREEN_HEIGHT), (0, 0, 0), -1)
    cv2.addWeighted(overlay, 0.8, frame, 0.2, 0, frame)
    
    # Game Over
    title = "GAME OVER"
    text_size = cv2.getTextSize(title, cv2.FONT_HERSHEY_SIMPLEX, 3, 5)[0]
    cv2.putText(frame, title,
               (SCREEN_WIDTH//2 - text_size[0]//2, 200),
               cv2.FONT_HERSHEY_SIMPLEX, 3, (0, 0, 255), 5)
    
    # Stats
    stats = [
        f"Final Score: {score}",
        f"Level Reached: {level}",
        f"Max Combo: {max_combo}",
        "",
        "Wave object to RESTART"
    ]
    
    y_pos = 350
    for line in stats:
        text_size = cv2.getTextSize(line, cv2.FONT_HERSHEY_SIMPLEX, 1.3, 3)[0]
        cv2.putText(frame, line,
                   (SCREEN_WIDTH//2 - text_size[0]//2, y_pos),
                   cv2.FONT_HERSHEY_SIMPLEX, 1.3, (255, 255, 255), 3)
        y_pos += 70

# ---------- Start webcam ----------
cap = cv2.VideoCapture(0)
cap.set(cv2.CAP_PROP_FRAME_WIDTH, SCREEN_WIDTH)
cap.set(cv2.CAP_PROP_FRAME_HEIGHT, SCREEN_HEIGHT)

# Create control window with trackbars
cv2.namedWindow("Air Slash Game")
cv2.createTrackbar("Brush Size", "Air Slash Game", brush_thickness, 15, on_thickness_change)
cv2.createTrackbar("Smoothing", "Air Slash Game", smoothing_window, 10, on_smoothing_change)

kernel = np.ones((5, 5), np.uint8)
clock = time.time()

print("=== AIR SLASH GAME ===")
print("Hold up a GREEN OBJECT (marker, ball, toy) to play!")
print("Press 'Q' to quit")
print("\nControls:")
print("- Brush Size trackbar: Adjust trail thickness (1-15)")
print("- Smoothing trackbar: Adjust smoothness (1-10)")
print("\nTip: For better detection:")
print("- Use a bright green object")
print("- Good lighting helps")
print("- Avoid green background")
print("\nHSV Range Adjustment:")
print("For lime green: Lower_hsv = np.array([35, 50, 50])")
print("For dark green: Upper_hsv = np.array([85, 255, 200])")

while True:
    ret, frame = cap.read()
    if not ret:
        print("Failed to grab frame. Check camera permissions!")
        break
    
    frame = cv2.flip(frame, 1)
    frame = cv2.resize(frame, (SCREEN_WIDTH, SCREEN_HEIGHT))
    hsv = cv2.cvtColor(frame, cv2.COLOR_BGR2HSV)
    
    # ---------- Detect green color ----------
    mask = cv2.inRange(hsv, Lower_hsv, Upper_hsv)
    mask = cv2.erode(mask, kernel, iterations=2)
    mask = cv2.morphologyEx(mask, cv2.MORPH_OPEN, kernel)
    mask = cv2.dilate(mask, kernel, iterations=2)
    
    cnts, _ = cv2.findContours(mask.copy(), cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
    center = None
    
    if len(cnts) > 0:
        cnt = sorted(cnts, key=cv2.contourArea, reverse=True)[0]
        area = cv2.contourArea(cnt)
        
        # Only detect if area is significant
        if area > 400:
            ((x, y), radius) = cv2.minEnclosingCircle(cnt)
            
            if radius > 12:
                M = cv2.moments(cnt)
                if M["m00"] != 0:
                    raw_x = int(M["m10"] / M["m00"])
                    raw_y = int(M["m01"] / M["m00"])
                    
                    # Apply Kalman filtering for smooth tracking
                    smooth_x, smooth_y = kalman_filter.update(raw_x, raw_y)
                    center = (smooth_x, smooth_y)
                    
                    trail_points.appendleft(center)
                    
                    # Draw marker position with glow
                    cv2.circle(frame, center, int(radius)+5, (0, 255, 100), 2)
                    cv2.circle(frame, center, int(radius), (0, 255, 0), 3)
                    
                    # Check for game state transitions
                    if game_state == "MENU" and len(trail_points) > 8:
                        if not snapshot_taken:
                            # Take snapshot
                            player_snapshot = frame.copy()
                            snapshot_taken = True
                        else:
                            # Start countdown
                            reset_game()
                    elif game_state == "GAME_OVER" and len(trail_points) > 8:
                        snapshot_taken = False
                        player_snapshot = None
                        game_state = "MENU"
                        trail_points.clear()
                        smoothed_trail.clear()
    else:
        if len(trail_points) > 0:
            trail_points.clear()
            smoothed_trail.clear()
    
    # ---------- Apply smoothing to trail ----------
    if len(trail_points) > 2:
        smoothed_trail = deque(smooth_points(trail_points, smoothing_window), maxlen=30)
    else:
        smoothed_trail = trail_points.copy()
    
    # ---------- Draw smooth slash trail with interpolation ----------
    trail_list = list(smoothed_trail)
    for i in range(1, len(trail_list)):
        if trail_list[i-1] is None or trail_list[i] is None:
            continue
        
        # Interpolate between points for ultra-smooth lines
        interpolated = interpolate_points(trail_list[i-1], trail_list[i], 3)
        
        # Draw interpolated segments
        for j in range(len(interpolated) - 1):
            # Calculate thickness based on position in trail (thicker at front)
            thickness_factor = (len(trail_list) - i) / len(trail_list)
            current_thickness = int(brush_thickness * thickness_factor) + 2
            
            # Glow effect (outer layer)
            cv2.line(frame, interpolated[j], interpolated[j+1], 
                    (100, 255, 100), current_thickness + 6)
            # Middle glow
            cv2.line(frame, interpolated[j], interpolated[j+1], 
                    (150, 255, 150), current_thickness + 3)
            # Main trail (bright green)
            cv2.line(frame, interpolated[j], interpolated[j+1], 
                    (0, 255, 0), current_thickness)
    
    # ---------- Game Logic ----------
    if game_state == "COUNTDOWN":
        # Handle countdown
        countdown_timer += 1
        if countdown_timer >= 60:  # 1 second per count (at 60 FPS)
            countdown_timer = 0
            countdown_value -= 1
            if countdown_value < 0:
                game_state = "PLAYING"
        
        draw_countdown(frame)
    
    elif game_state == "PLAYING":
        # Check for level up
        if score >= score_threshold * level:
            level_up()
            # Show level up message
            level_up_text = f"LEVEL {level}!"
            text_size = cv2.getTextSize(level_up_text, cv2.FONT_HERSHEY_SIMPLEX, 2.5, 5)[0]
            x_pos = SCREEN_WIDTH//2 - text_size[0]//2
            # Flashing effect
            for offset in [(4,4), (-4,4), (4,-4), (-4,-4)]:
                cv2.putText(frame, level_up_text, (x_pos+offset[0], SCREEN_HEIGHT//2+offset[1]),
                           cv2.FONT_HERSHEY_SIMPLEX, 2.5, (0, 150, 255), 3)
            cv2.putText(frame, level_up_text, (x_pos, SCREEN_HEIGHT//2),
                       cv2.FONT_HERSHEY_SIMPLEX, 2.5, (0, 255, 255), 5)
        
        # Spawn objects
        spawn_timer += 1
        if spawn_timer >= spawn_rate:
            # Bomb chance increases with level (2% per level, max 15%)
            bomb_chance_increase = min((level - 1) * 2, 15)
            
            # Spawn multiple fruits/bombs at once
            spawn_count = fruits_per_spawn
            spacing = 200  # Horizontal spacing between objects
            
            # Calculate starting position to center the group
            total_width = (spawn_count - 1) * spacing
            start_offset = -total_width / 2
            
            for i in range(spawn_count):
                x_offset = start_offset + (i * spacing)
                # Add some randomness to offset
                x_offset += random.randint(-50, 50)
                falling_objects.append(FallingObject(speed_multiplier, bomb_chance_increase, x_offset))
            
            spawn_timer = 0
        
        # No more time-based difficulty - only score-based now
        
        # Update objects
        objects_to_remove = []
        for obj in falling_objects:
            obj.update()
            obj.draw(frame)
            
            # Check collision with smoothed trail
            if not obj.slashed and obj.check_collision(smoothed_trail):
                obj.slashed = True
                
                if obj.type == 'bomb':
                    # Hit bomb - lose life
                    lives -= 1
                    combo = 0
                    # Flash effect
                    overlay = frame.copy()
                    cv2.rectangle(overlay, (0, 0), (SCREEN_WIDTH, SCREEN_HEIGHT), 
                                (0, 0, 255), -1)
                    cv2.addWeighted(overlay, 0.3, frame, 0.7, 0, frame)
                else:
                    # Hit fruit - gain points
                    combo += 1
                    max_combo = max(max_combo, combo)
                    score += obj.points * combo
                    # Particle effect
                    for _ in range(8):
                        px = int(obj.x + random.randint(-30, 30))
                        py = int(obj.y + random.randint(-30, 30))
                        cv2.circle(frame, (px, py), random.randint(3, 8), obj.color, -1)
                
                objects_to_remove.append(obj)
            
            # Remove if off screen
            elif obj.y > SCREEN_HEIGHT + 50:
                if obj.type != 'bomb' and not obj.slashed:
                    # Missed a fruit
                    lives -= 1
                    combo = 0
                objects_to_remove.append(obj)
        
        # Remove slashed/missed objects
        for obj in objects_to_remove:
            falling_objects.remove(obj)
        
        # Check game over
        if lives <= 0:
            game_state = "GAME_OVER"
        
        # Draw UI
        draw_ui(frame)
    
    elif game_state == "MENU":
        draw_menu(frame)
    
    elif game_state == "GAME_OVER":
        draw_game_over(frame)
    
    # ---------- Show window ----------
    cv2.imshow("Air Slash Game", frame)
    
    # Press 'q' to quit
    if cv2.waitKey(1) & 0xFF == ord('q'):
        break

cap.release()
cv2.destroyAllWindows()