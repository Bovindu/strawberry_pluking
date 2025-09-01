import numpy as np
import zmq
from collections import deque
from ultralytics import YOLO

# --- YOLO model ---
model = YOLO("my_model.pt")

# --- ZMQ Context ---
ctx = zmq.Context()

# Frame receiving
frame_socket = ctx.socket(zmq.REP)
frame_socket.bind("tcp://*:5555")

# Coordinate receiving
coord_socket = ctx.socket(zmq.PULL)
coord_socket.bind("tcp://*:5556")

# Shared recent coordinates buffer
recent_coords = deque(maxlen=10)

# Arm & Calibration Constants
L1, L2 = 14.0, 14.0  # arm link lengths (cm)
R = np.array([
    [-0.984821, 0.010305, 0.173265],
    [0.165200, -0.250623, 0.953885],
    [0.053254, 0.968030, 0.245116]
])
t = np.array([-195.476590, -699.236184, -200.740947])

# End Effector
ex = 7.0
ey = 9.0