import tkinter as tk
from tkinter import messagebox
import numpy as np


class ProjectileSimulatorApp:
    def __init__(self, root):
        self.root = root
        self.root.title("Projectile Simulator")  # Set the title of the main window
        self.root.geometry("400x300")  # Set the size of the main window

        # Label for the title
        tk.Label(root, text="Projectile Simulator", font=("Helvetica", 16, "bold")).pack(pady=10)
        
        # Label for the scenario selection prompt
        tk.Label(root, text="Choose a Scenario:").pack(pady=10)

        # Buttons for selecting scenarios
        tk.Button(root, text="Day Scenario", command=lambda: ScenarioWindow("day")).pack(pady=5)
        tk.Button(root, text="Track Scenario", command=lambda: ScenarioWindow("track")).pack(pady=5)
        tk.Button(root, text="Space Scenario", command=lambda: ScenarioWindow("space")).pack(pady=5)
        
        # Button for displaying instructions
        tk.Button(root, text="Instructions", command=self.show_instructions).pack(pady=10)

    @staticmethod
    def show_instructions():
        # Instructions for the user on how to use the simulator
        instructions = (
            "Welcome to the Projectile Simulator!\n\n"
            "Instructions:\n"
            "1. Choose a scenario: Day, Track, or Space.\n"
            "2. Use the sliders to set the initial velocity and launch angle.\n"
            "3. Click 'Animate' to see the ball's trajectory.\n"
            "4. Use 'Pause/Resume' to control the animation.\n\n"
            "Have fun exploring projectile motion!"
        )
        messagebox.showinfo("Instruction Manual", instructions)  # Show instructions in a message box


class ScenarioWindow:
    def __init__(self, scenario):
        self.scenario = scenario
        self.is_paused = False  # Flag to track if animation is paused
        self.sim_window = tk.Toplevel()  # Create a new window for the simulation
        self.sim_window.title("Projectile Simulator")  # Set window title
        self.sim_window.geometry("800x500")  # Set window size

        # Get gravity, background, and ground color based on the scenario
        self.g, self.background, self.ground_color = self.get_scenario_settings()

        # Create the canvas for drawing the simulation
        self.canvas = tk.Canvas(self.sim_window, width=500, height=300, bg=self.background)
        self.canvas.grid(row=0, column=0, columnspan=4, pady=10)
        
        # Set the ground height and draw the ground rectangle
        self.ground_y = 250
        self.canvas.create_rectangle(0, self.ground_y, 500, 300, fill=self.ground_color)

        # Create scenario-specific graphics (e.g., sun, stars, track lines)
        self.create_scenario_graphics()

        # Create a ball (circle) that represents the projectile
        self.ball = self.canvas.create_oval(10, self.ground_y - 10, 20, self.ground_y, fill="red")

        # Create controls (sliders and buttons)
        self.create_controls()

    def get_scenario_settings(self):
        # Return different settings based on the scenario type (gravity, background, ground color)
        settings = {
            "day": (9.81, "lightblue", "green"),  # Day scenario settings
            "track": (9.81, "lightyellow", "orange"),  # Track scenario settings
            "space": (1.62, "black", "gray")  # Space scenario settings
        }
        return settings.get(self.scenario, (9.81, "white", "brown"))  # Default settings if no match

    def create_scenario_graphics(self):
        # Scenario-specific graphics (e.g., sun, moon, stars, track line)
        if self.scenario == "day":
            self.canvas.create_oval(50, 50, 100, 100, fill="yellow")  # Sun graphic for "day" scenario
        elif self.scenario == "space":
            self.canvas.create_oval(100, 100, 150, 150, fill="gray")  # Moon graphic for "space" scenario
            for _ in range(20):  # Draw random stars for "space" scenario
                x_star = np.random.randint(0, 500)
                y_star = np.random.randint(0, 250)
                self.canvas.create_oval(x_star, y_star, x_star+3, y_star+3, fill="white")
        elif self.scenario == "track":
            self.canvas.create_line(0, 230, 500, 230, fill="white", dash=(5, 5))  # Track line for "track" scenario

    def create_controls(self):
        # Create sliders for user input (initial velocity, launch angle, drag coefficient, air density)
        self.velocity_slider = self.create_slider("Initial Velocity (m/s):", 0, 100, 1)
        self.angle_slider = self.create_slider("Launch Angle (degrees):", 0, 90, 2)
        self.drag_slider = self.create_slider("Drag Coefficient (C_d):", 0, 1, 3, 0.47, 0.01)
        self.density_slider = self.create_slider("Air Density (ρ):", 0, 2, 4, 1.225, 0.01)

        # Buttons for animation control (start animation, pause/resume)
        tk.Button(self.sim_window, text="Animate", command=self.animate).grid(row=5, column=0, pady=10)
        tk.Button(self.sim_window, text="Pause/Resume", command=self.toggle_pause).grid(row=5, column=1, pady=10)

    def create_slider(self, label, from_, to, row, default=0, resolution=1):
        # Create a slider for parameter input (e.g., initial velocity, launch angle)
        tk.Label(self.sim_window, text=label).grid(row=row, column=0, padx=10, pady=5)
        slider = tk.Scale(self.sim_window, from_=from_, to=to, orient="horizontal", length=300, resolution=resolution)
        slider.set(default)
        slider.grid(row=row, column=1, padx=10, pady=5)
        return slider

    def toggle_pause(self):
        # Toggle the pause flag to pause/resume the animation
        self.is_paused = not self.is_paused

    def animate(self):
        # Get user input values (initial velocity, launch angle, drag coefficient, air density)
        v0 = self.velocity_slider.get()
        angle = self.angle_slider.get()
        drag_coefficient = self.drag_slider.get()
        air_density = self.density_slider.get()

        # Start the animation by creating a ProjectileMotion instance and calling its start_animation method
        ProjectileMotion(v0, angle, self.canvas, self.ball, self.ground_y, self.g,
                          drag_coefficient, air_density, 0.05, self).start_animation()


class ProjectileMotion:
    def __init__(self, v0, angle, canvas, ball, ground_y, g, drag_coefficient, air_density, area, window):
        self.v0 = v0  # Initial velocity
        self.angle = np.radians(angle)  # Convert angle to radians
        self.canvas = canvas  # Reference to the canvas for drawing
        self.ball = ball  # Reference to the ball object
        self.ground_y = ground_y  # Ground Y position (for drawing the ground)
        self.g = g  # Gravity value
        self.drag_coefficient = drag_coefficient  # Drag coefficient
        self.air_density = air_density  # Air density
        self.area = area  # Cross-sectional area of the projectile
        self.window = window  # Reference to the window object

        # Initial velocity components in the x and y directions
        self.vx = v0 * np.cos(self.angle)
        self.vy = v0 * np.sin(self.angle)
        self.x = 0  # Initial x position
        self.y = 0  # Initial y position
        self.dt = 0.01  # Time step for simulation
        self.mass = 1.0  # Mass of the projectile (assumed to be 1 kg)

        self.x_positions = []  # List to store x positions of the projectile for plotting
        self.y_positions = []  # List to store y positions of the projectile for plotting

    def calculate_trajectory(self):
        # Simulate the trajectory of the projectile using the physics equations
        while self.y >= 0:  # Continue until the projectile hits the ground
            v = np.hypot(self.vx, self.vy)  # Magnitude of velocity
            if v == 0:
                break

            # Calculate the drag force
            drag_force = 0.5 * self.drag_coefficient * self.air_density * self.area * v**2
            drag_acceleration = drag_force / self.mass

            # Acceleration due to gravity and drag
            ax = -drag_acceleration * (self.vx / v)
            ay = -self.g - drag_acceleration * (self.vy / v)

            # Update velocity components based on acceleration
            self.vx += ax * self.dt
            self.vy += ay * self.dt

            # Update position based on velocity
            self.x += self.vx * self.dt
            self.y += self.vy * self.dt

            # Store the current positions for plotting
            self.x_positions.append(self.x)
            self.y_positions.append(self.y)

    def start_animation(self):
        # Normalize the x and y positions for canvas display
        self.calculate_trajectory()

        canvas_width = 500  # Canvas width for display
        canvas_height = 300  # Canvas height for display
        x_normalized = np.array(self.x_positions) / max(self.x_positions) * canvas_width
        y_normalized = canvas_height - (np.array(self.y_positions) / max(self.y_positions) * (canvas_height - self.ground_y))

        def update_ball_position(i):
            # Update the position of the ball on the canvas
            if i < len(x_normalized) and not self.window.is_paused:
                self.canvas.coords(self.ball, x_normalized[i] - 5, y_normalized[i] - 5,
                                   x_normalized[i] + 5, y_normalized[i] + 5)
                self.canvas.after(10, update_ball_position, i + 1)  # Schedule the next frame

        update_ball_position(0)  # Start the animation by updating the ball's position


if __name__ == "__main__":
    # Create the main window and start the Tkinter event loop
    root = tk.Tk()
    app = ProjectileSimulatorApp(root)
    root.mainloop()
