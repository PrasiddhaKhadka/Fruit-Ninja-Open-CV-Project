# 🍉 Fruits Ninja - OpenCV Game

A fun, interactive **Fruits Ninja-style game** built with Python and OpenCV that uses your webcam and a colored object for gameplay. Slice fruits by moving a colored marker in front of your camera!

![Game Preview](https://img.shields.io/badge/Python-3.10+-blue.svg)
![OpenCV](https://img.shields.io/badge/OpenCV-4.x-green.svg)
![License](https://img.shields.io/badge/license-MIT-orange.svg)

---

## 📋 Table of Contents

- [Features](#-features)
- [System Requirements](#-system-requirements)
- [Installation](#-installation)
  - [Method 1: Using Conda (Recommended)](#method-1-using-conda-recommended)
  - [Method 2: Using pip and venv](#method-2-using-pip-and-venv)
- [Project Structure](#-project-structure)
- [How to Play](#-how-to-play)
- [Game Controls](#-game-controls)
- [Configuration](#-configuration)
- [Troubleshooting](#-troubleshooting)
- [Advanced Usage](#-advanced-usage)
- [Contributing](#-contributing)
- [License](#-license)

---

## 🎮 Features

- **Real-time object tracking** using color detection
- **Interactive gameplay** with webcam input
- **Fruit slicing mechanics** with visual trail effects
- **Score tracking** and combo system
- **Customizable color detection** for different markers
- **Cross-platform support** (macOS, Windows, Linux)
- **Lightweight and fast** performance
- **Easy setup** with minimal dependencies

---

## 🖥 System Requirements

### Minimum Requirements
- **Python**: 3.10 or higher (3.12 recommended)
- **Operating System**: macOS 10.14+, Windows 10+, or Linux (Ubuntu 20.04+)
- **Webcam**: Built-in or external USB webcam
- **RAM**: 2GB minimum (4GB recommended)
- **Processor**: Dual-core CPU or better

### Recommended Setup
- Python 3.12
- 4GB RAM
- 720p or higher resolution webcam
- Good lighting conditions for optimal color detection

---

## 🚀 Installation

### Method 1: Using Conda (Recommended)

Conda provides better environment isolation and package management.

#### Step 1: Install Conda

If you don't have Conda installed:
- Download [Miniconda](https://docs.conda.io/en/latest/miniconda.html) or [Anaconda](https://www.anaconda.com/download)
- Follow the installation instructions for your OS

#### Step 2: Clone the Repository

```bash
# Navigate to your desired directory
cd ~/Desktop

# Clone the repository
git clone <your-repo-url> fruits_ninja
cd fruits_ninja
```

Or download and extract the ZIP file manually.

#### Step 3: Create Conda Environment

```bash
# Create a new environment with Python 3.12
conda create -n fruits_ninja python=3.12 -y

# Activate the environment
conda activate fruits_ninja
```

#### Step 4: Install Dependencies

```bash
# Install core dependencies
pip install numpy opencv-python

# Optional: Install additional packages for enhanced features
pip install matplotlib scipy
```

#### Step 5: Verify Installation

```bash
# Check if packages are installed correctly
python -c "import cv2; print('OpenCV version:', cv2.__version__)"
python -c "import numpy; print('NumPy version:', numpy.__version__)"
```

#### Step 6: Run the Game

```bash
python main.py
```

**Note**: Press `q` to quit the game. Make sure your webcam is allowed access (macOS may ask for permission).

---

### Method 2: Using pip and venv

For users who prefer standard Python virtual environments.

#### Step 1: Clone the Repository

```bash
cd ~/Desktop
git clone <your-repo-url> fruits_ninja
cd fruits_ninja
```

#### Step 2: Create Virtual Environment

```bash
# Create virtual environment
python3 -m venv venv

# Activate the environment
# On macOS/Linux:
source venv/bin/activate

# On Windows:
venv\Scripts\activate
```

#### Step 3: Install Dependencies

```bash
pip install --upgrade pip
pip install -r requirements.txt
```

If `requirements.txt` doesn't exist, create it with:

```txt
numpy>=1.24.0
opencv-python>=4.8.0
matplotlib>=3.7.0
scipy>=1.11.0
```

#### Step 4: Run the Game

```bash
python main.py
```

---

## 📁 Project Structure

```
fruits-ninja-opencv/
│
├── main.py                 # Main game file
├── README.md              # This file
├── requirements.txt       # Python dependencies
├── .gitignore            # Git ignore file
│
├── assets/               # Game assets (optional)
│   ├── images/          # Fruit images, backgrounds
│   ├── sounds/          # Sound effects (if implemented)
│   └── fonts/           # Custom fonts
│
├── src/                  # Source code modules (optional organization)
│   ├── detector.py      # Color detection module
│   ├── game_logic.py    # Game mechanics
│   └── utils.py         # Utility functions
│
└── docs/                # Additional documentation
    └── calibration.md   # Color calibration guide
```

---

## 🎮 How to Play

### Setup Your Marker

1. Find a **solid-colored object** (preferably blue, but customizable):
   - Blue marker cap (recommended)
   - Colored tape on a stick
   - Colored glove
   - Any bright, solid-colored object

2. Ensure good **lighting conditions**:
   - Face a light source
   - Avoid backlighting
   - Use consistent lighting for better tracking

### Gameplay Instructions

1. **Launch the game**: Run `python main.py`
2. **Position yourself**: Sit in front of your webcam (2-3 feet away)
3. **Hold your marker**: Keep it visible in the camera frame
4. **Slice fruits**: Move your marker through fruits appearing on screen
5. **Use the trail**: The game detects your object and draws a trail on the screen
6. **Build combos**: Slice multiple fruits quickly for bonus points
7. **Reset trail**: Press the **CLEAR** button on top of the game window to reset your trail

### Scoring

- **Single fruit**: 10 points
- **Combo multiplier**: 2x, 3x, 4x for consecutive slices
- **Perfect slice**: Bonus points for center hits
- **Lives**: You start with 3 lives (lose one for each missed fruit)

---

## 🎯 Game Controls

### Keyboard Controls

| Key | Action |
|-----|--------|
| `q` | Quit the game |
| `r` | Restart game |
| `c` | Clear trail/reset |
| `p` | Pause/Resume |
| `h` | Show/Hide help |
| `ESC` | Exit to menu |

### On-Screen Controls

- **CLEAR Button**: Click to reset the drawing trail
- **PAUSE Button**: Click to pause the game (if available)

---

## ⚙️ Configuration

### Customize Color Detection

Edit the color detection range in `main.py`:

```python
# HSV color range for blue object (default)
lower_blue = np.array([90, 50, 50])
upper_blue = np.array([130, 255, 255])

# For red object:
# lower_red = np.array([0, 120, 70])
# upper_red = np.array([10, 255, 255])

# For green object:
# lower_green = np.array([40, 40, 40])
# upper_green = np.array([80, 255, 255])
```

### Calibration Tool

Run a calibration script to find optimal HSV values for your marker:

```bash
python calibrate_color.py
```

Use the trackbars to adjust:
- **H (Hue)**: Color tone (0-179)
- **S (Saturation)**: Color intensity (0-255)
- **V (Value)**: Brightness (0-255)

### Game Settings

Modify game parameters in `main.py`:

```python
# Game difficulty
FRUIT_SPAWN_RATE = 60  # Frames between spawns (lower = harder)
FRUIT_SPEED = 5        # Pixel movement per frame
MAX_LIVES = 3          # Starting lives

# Display settings
WINDOW_WIDTH = 1280
WINDOW_HEIGHT = 720
FPS = 30

# Trail settings
TRAIL_LENGTH = 20      # Number of points in trail
TRAIL_THICKNESS = 3    # Line thickness
```

---

## 🔧 Troubleshooting

### Camera Not Working

**Problem**: "Cannot access camera" or black screen

**Solutions**:

1. **Check permissions (macOS)**:
   ```
   System Preferences → Security & Privacy → Camera
   → Enable for Terminal/Python
   ```

2. **Check permissions (Windows)**:
   ```
   Settings → Privacy → Camera
   → Allow desktop apps to access camera
   ```

3. **Try different camera index**:
   ```python
   # In main.py, change:
   cap = cv2.VideoCapture(0)  # Try 0, 1, or 2
   ```

4. **Close other apps**: Ensure no other application is using the camera (Zoom, Skype, Teams, etc.)

### Poor Color Detection

**Problem**: Object not being tracked properly

**Solutions**:
1. **Improve lighting**: Face a window or light source
2. **Use a brighter marker**: Choose a more vivid color
3. **Adjust HSV range**: Run calibration tool or manually adjust values
4. **Check camera quality**: Clean the lens
5. **Reduce background clutter**: Use a plain background

### Low Frame Rate / Lag

**Problem**: Game running slowly

**Solutions**:
1. **Close other applications** to free up resources
2. **Reduce resolution**:
   ```python
   cap.set(cv2.CAP_PROP_FRAME_WIDTH, 640)
   cap.set(cv2.CAP_PROP_FRAME_HEIGHT, 480)
   ```
3. **Update graphics drivers**
4. **Check CPU usage** - close unnecessary background processes

### ImportError / Module Not Found

**Problem**: `ModuleNotFoundError: No module named 'cv2'`

**Solutions**:

1. **Verify environment is activated**:
   ```bash
   conda activate fruits_ninja
   # You should see (fruits_ninja) in your prompt
   ```

2. **Reinstall OpenCV**:
   ```bash
   pip uninstall opencv-python
   pip install opencv-python
   ```

3. **Check Python version**:
   ```bash
   python --version  # Should be 3.10+
   ```

### Environment Issues

**Problem**: Environment not working after moving project folder

**Solution**: The Conda environment is stored separately from your project. As long as the packages are installed in `fruits_ninja`, you can move the project folder anywhere. Just remember to activate the environment:

```bash
conda activate fruits_ninja
cd /path/to/new/location/fruits_ninja
python main.py
```

### macOS Specific Issues

**Problem**: Permission denied errors

**Solution**:
```bash
# Give Terminal full disk access
System Preferences → Security & Privacy → Privacy
→ Full Disk Access → Add Terminal
```

### Windows Specific Issues

**Problem**: OpenCV installation fails

**Solution**:
- Install [Visual C++ Redistributable](https://aka.ms/vs/17/release/vc_redist.x64.exe) from Microsoft
- Then reinstall opencv-python:
  ```bash
  pip install opencv-python
  ```

---

## 🔬 Advanced Usage

### Custom Fruit Images

Add your own fruit images to `assets/images/`:

```python
import cv2

# Load custom fruit
fruit_img = cv2.imread('assets/images/watermelon.png', cv2.IMREAD_UNCHANGED)

# Use in game
fruits_list.append({
    'image': fruit_img,
    'x': x_pos,
    'y': y_pos,
    'points': 15
})
```

### Multiple Color Detection

Track multiple objects simultaneously:

```python
# Define multiple color ranges
colors = {
    'blue': ([90, 50, 50], [130, 255, 255]),
    'red': ([0, 120, 70], [10, 255, 255]),
    'green': ([40, 40, 40], [80, 255, 255])
}

# Detect all colors
for color_name, (lower, upper) in colors.items():
    mask = cv2.inRange(hsv, np.array(lower), np.array(upper))
    # Process each color...
```

### Recording Gameplay

Save your gameplay:

```python
# Initialize video writer
fourcc = cv2.VideoWriter_fourcc(*'mp4v')
out = cv2.VideoWriter('gameplay.mp4', fourcc, 30.0, (1280, 720))

# In game loop
out.write(frame)

# When done
out.release()
```

### Adding Sound Effects

Install pygame for sound:

```bash
pip install pygame
```

```python
import pygame

pygame.mixer.init()
slice_sound = pygame.mixer.Sound('assets/sounds/slice.wav')

# Play on slice
slice_sound.play()
```

---

## 🤝 Contributing

Contributions are welcome! Here's how you can help:

### Reporting Bugs

1. Check if the issue already exists in the Issues tab
2. Create a detailed bug report including:
   - Operating system and version
   - Python version
   - Steps to reproduce
   - Error messages
   - Screenshots/videos (if applicable)

### Suggesting Features

Open an issue with:
- Clear feature description
- Use case explanation
- Mockups or examples (if applicable)

### Submitting Pull Requests

1. Fork the repository
2. Create a feature branch: `git checkout -b feature-name`
3. Make your changes
4. Test thoroughly
5. Commit: `git commit -m "Add feature: description"`
6. Push: `git push origin feature-name`
7. Open a pull request

### Code Style

- Follow PEP 8 guidelines
- Add comments for complex logic
- Include docstrings for functions
- Write meaningful commit messages

---

## 📝 Notes

- Always activate the `fruits_ninja` environment before running the game:
  ```bash
  conda activate fruits_ninja
  python main.py
  ```
- If you move the project folder, the environment will still work as long as the packages are installed in `fruits_ninja`
- For best results, use the game in a well-lit environment with a plain background
- Experiment with different colored markers to find what works best with your lighting conditions

---

## 📄 License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

---

## 🙏 Credits

- **OpenCV**: Computer vision library
- **NumPy**: Numerical computing library
- **Python Community**: For excellent documentation and support

---

## 📧 Contact

For questions, suggestions, or issues:
- Open an issue on GitHub
- Contact: your.email@example.com
- Project Link: https://github.com/yourusername/fruits-ninja-opencv

---

## 🎉 Enjoy!

**Enjoy slicing fruits with your blue marker!** 🍉🍌🍎

Happy gaming! If you enjoy this project, please give it a ⭐ on GitHub!