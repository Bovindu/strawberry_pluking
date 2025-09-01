import tkinter as tk
from tkinter import messagebox
import numpy as np

def compute_transform(src_points, dst_points):
    """
    Compute the best-fit rigid transform (R,t) aligning src_points to dst_points.
    Uses centroids and SVD (Kabsch algorithm) as described in reference:contentReference[oaicite:19]{index=19}:contentReference[oaicite:20]{index=20}.
    src_points and dst_points must be Nx3 lists or arrays.
    """
    A = np.array(src_points, dtype=float)
    B = np.array(dst_points, dtype=float)
    # Compute centroids
    centroid_A = A.mean(axis=0)
    centroid_B = B.mean(axis=0)
    # Center the points
    AA = A - centroid_A
    BB = B - centroid_B
    # Compute covariance matrix
    H = AA.T @ BB
    U, S, Vt = np.linalg.svd(H)
    R = Vt.T @ U.T
    # Ensure a proper rotation (no reflection)
    if np.linalg.det(R) < 0:
        Vt[2,:] *= -1
        R = Vt.T @ U.T
    # Compute translation
    t = centroid_B - R @ centroid_A
    return R, t

class TransformGUI:
    def __init__(self, root):
        root.title("Camera-to-Robot Calibration")
        self.R = None
        self.t = None

        # Instructions
        tk.Label(root, text="Enter ≥3 corresponding points (Cam XYZ ↔ Robot XYZ):").grid(row=0, columnspan=6)

        # Column labels
        tk.Label(root, text="Cam X").grid(row=1, column=0)
        tk.Label(root, text="Cam Y").grid(row=1, column=1)
        tk.Label(root, text="Cam Z").grid(row=1, column=2)
        tk.Label(root, text="Robot X").grid(row=1, column=3)
        tk.Label(root, text="Robot Y").grid(row=1, column=4)
        tk.Label(root, text="Robot Z").grid(row=1, column=5)

        # Create entry fields for 3 points
        self.cam_entries = []
        self.robot_entries = []
        for i in range(3):
            row = i+2
            camX = tk.Entry(root, width=6); camY = tk.Entry(root, width=6); camZ = tk.Entry(root, width=6)
            robX = tk.Entry(root, width=6); robY = tk.Entry(root, width=6); robZ = tk.Entry(root, width=6)
            camX.grid(row=row, column=0); camY.grid(row=row, column=1); camZ.grid(row=row, column=2)
            robX.grid(row=row, column=3); robY.grid(row=row, column=4); robZ.grid(row=row, column=5)
            self.cam_entries.append((camX, camY, camZ))
            self.robot_entries.append((robX, robY, robZ))

        # Calibrate button
        tk.Button(root, text="Calibrate", command=self.calibrate).grid(row=5, column=0, columnspan=3)

        # New point entry
        tk.Label(root, text="New Camera Point:").grid(row=6, columnspan=6)
        tk.Label(root, text="Cam X").grid(row=7, column=0)
        tk.Label(root, text="Cam Y").grid(row=7, column=1)
        tk.Label(root, text="Cam Z").grid(row=7, column=2)
        self.new_camX = tk.Entry(root, width=6)
        self.new_camY = tk.Entry(root, width=6)
        self.new_camZ = tk.Entry(root, width=6)
        self.new_camX.grid(row=8, column=0); self.new_camY.grid(row=8, column=1); self.new_camZ.grid(row=8, column=2)
        tk.Label(root, text="Robot X").grid(row=7, column=3)
        tk.Label(root, text="Robot Y").grid(row=7, column=4)
        tk.Label(root, text="Robot Z").grid(row=7, column=5)
        self.out_rx = tk.Label(root, text="-", width=6)
        self.out_ry = tk.Label(root, text="-", width=6)
        self.out_rz = tk.Label(root, text="-", width=6)
        self.out_rx.grid(row=8, column=3); self.out_ry.grid(row=8, column=4); self.out_rz.grid(row=8, column=5)

        tk.Button(root, text="Transform", command=self.transform_point).grid(row=9, column=0, columnspan=3)

    def calibrate(self):
    # Read input points from GUI
        cam_pts, rob_pts = [], []
        for (cx, cy, cz), (rx, ry, rz) in zip(self.cam_entries, self.robot_entries):
            try:
                cam_pts.append([float(cx.get()), float(cy.get()), float(cz.get())])
                rob_pts.append([float(rx.get()), float(ry.get()), float(rz.get())])
            except ValueError:
                messagebox.showerror("Input error", "Please enter numeric values for all fields.")
                return

        if len(cam_pts) < 3:
            messagebox.showerror("Error", "Enter at least 3 points.")
            return

        # Compute transform (R,t) from points
        R, t = compute_transform(cam_pts, rob_pts)
        self.R, self.t = R, t

        # Export to file
        try:
            with open("calibration_result.txt", "w") as f:
                f.write("Rotation Matrix (R):\n")
                for row in R:
                    f.write("  " + ", ".join(f"{v:.6f}" for v in row) + "\n")
                f.write("\nTranslation Vector (t):\n")
                f.write("  " + ", ".join(f"{v:.6f}" for v in t) + "\n")
            messagebox.showinfo("Calibrate", "Calibration complete.\nResults saved to calibration_result.txt")
        except Exception as e:
            messagebox.showerror("File Error", f"Could not write to file:\n{e}")


    def transform_point(self):
        if self.R is None:
            messagebox.showerror("Error", "Calibration not done yet.")
            return
        try:
            point_cam = np.array([float(self.new_camX.get()),
                                  float(self.new_camY.get()),
                                  float(self.new_camZ.get())])
        except ValueError:
            messagebox.showerror("Input error", "Enter a valid camera point.")
            return
        # Apply transform: p_robot = R*p_cam + t
        p_robot = self.R @ point_cam + self.t
        # Display result
        self.out_rx.config(text=f"{p_robot[0]:.2f}")
        self.out_ry.config(text=f"{p_robot[1]:.2f}")
        self.out_rz.config(text=f"{p_robot[2]:.2f}")

if __name__ == "__main__":
    root = tk.Tk()
    TransformGUI(root)
    root.mainloop()
