import numpy as np
import serial, time
from config import L1, L2

class RobotArm:
    def __init__(self):
        self.ser = None

    def connect(self, port):
        if self.ser is not None and self.ser.is_open:
            self.ser.close()
        self.ser = serial.Serial(port, 19200, timeout=1)
        time.sleep(2)

    def inverse_kinematics(self, x, y, z):
        theta0 = np.arctan2(y, x)
        r = np.sqrt(x**2 + y**2)
        D = (r**2 + z**2 - L1**2 - L2**2) / (2 * L1 * L2)

        if abs(D) > 1.0:
            raise ValueError("Target out of reach")

        theta2 = np.arctan2(-np.sqrt(1 - D**2), D)
        theta1 = np.arctan2(z, r) - np.arctan2(L2 * np.sin(theta2), L1 + L2 * np.cos(theta2))

        theta0_deg = np.degrees(theta0)
        theta1_deg = 90.0 - np.degrees(theta1)
        theta2_deg = 90.0 - (np.degrees(theta1) + np.degrees(theta2))

        elbow_angle = abs(theta1_deg - theta2_deg)
        if not 50 <= elbow_angle <= 130:
            raise ValueError(f"Elbow angle {elbow_angle:.1f}° out of range")

        return theta0_deg, theta1_deg, theta2_deg

    def send_command(self, theta0, theta1, theta2, gripper):
        cmd = f"0,0,{theta0:.1f},{theta1:.1f},{theta2:.1f},{gripper},800,600,"
        if self.ser and self.ser.writable():
            self.ser.write(cmd.encode())
