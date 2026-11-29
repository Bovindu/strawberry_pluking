import os
import numpy as np

# --- YOLO model ---
MODEL_PATH = os.path.join(os.path.dirname(os.path.abspath(__file__)), "my_model.pt")

# --- Kinect depth intrinsics (nominal, 640x480) ---
FX = FY = 285.63 * 2
CX, CY = 320.0, 240.0

# --- Arm & Calibration Constants ---
L1, L2 = 14.0, 14.0  # arm link lengths (cm)
R = np.array([
    [0.9850, 0.0085, 0.1723],
    [-0.1702, -0.1148, 0.9787],
    [-0.0281, 0.9934, 0.1116]
])
t = np.array([-173.28, -928.18, -207.98])

# --- End Effector ---
ex = 22.7
ey = 62.7
