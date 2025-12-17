import tkinter as tk
from tkinter import ttk, messagebox
import random
import time
import math

class SelfDrivingCarAgent:
    def __init__(self, root):
        self.root = root
        self.root.title("🚗 Self-Driving Car - Utility-Based Agent")
        self.root.geometry("1400x950")
        
        self.setup_styles()
        
        self.intersection_size = 400
        self.car_size = 20
        self.car_x = 50
        self.car_y = 200
        self.car_speed = 5
        self.car_speed_x = 0
        self.car_action = "STOP"
        self.utility_score = 0
        self.traffic_light = "RED"
        self.other_cars = []
        self.pedestrians = []
        self.collision_weight = -1000
        self.waiting_weight = -10
        self.traffic_flow_weight = 50
        self.smoothness_weight = 20
        self.time_step = 0
        self.max_steps = 50
        self.collisions = 0
        self.total_waiting = 0
        self.total_utility = 0
        
        self.setup_gui()
        self.initialize_simulation()
        
    def setup_styles(self):
        self.bg_color = '#f5f6fa'
        self.card_bg = '#ffffff'
        self.primary_color = '#2c3e50'
        self.secondary_color = '#3498db'
        self.danger_color = '#e74c3c'
        self.success_color = '#27ae60'
        self.warning_color = '#f39c12'
        self.root.configure(bg=self.bg_color)
        
    def setup_gui(self):
        main_container = ttk.Frame(self.root, padding="20")
        main_container.grid(row=0, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))
        
        header_frame = ttk.Frame(main_container)
        header_frame.grid(row=0, column=0, columnspan=2, sticky=(tk.W, tk.E), pady=(0, 20))
        
        ttk.Label(header_frame, text="🚗 Self-Driving Car at Intersection",
                 font=('Segoe UI', 18, 'bold'), foreground=self.primary_color).pack(side=tk.LEFT)
        ttk.Label(header_frame, text="Utility-Based Agent", font=('Segoe UI', 12),
                 foreground='#7f8c8d').pack(side=tk.LEFT, padx=(10, 0))
        
        left_panel = ttk.Frame(main_container)
        left_panel.grid(row=1, column=0, sticky=(tk.W, tk.E, tk.N, tk.S), padx=(0, 20))
        
        status_card = ttk.LabelFrame(left_panel, text="📊 Current Status", padding="15")
        status_card.pack(fill=tk.X, pady=(0, 15))
        
        stats_grid = ttk.Frame(status_card)
        stats_grid.pack(fill=tk.X, pady=10)
        
        stats = [("Action", self.car_action, "🚦"), ("Utility", f"{self.utility_score:.2f}", "📊"),
                ("Collisions", str(self.collisions), "⚠️"), ("Step", str(self.time_step), "⏱️")]
        
        for i, (label, value, icon) in enumerate(stats):
            stat_frame = ttk.Frame(stats_grid)
            stat_frame.grid(row=i//2, column=i%2, sticky=(tk.W, tk.E), padx=10, pady=5)
            ttk.Label(stat_frame, text=icon, font=('Arial', 14)).pack(side=tk.LEFT, padx=(0, 5))
            ttk.Label(stat_frame, text=label, font=('Segoe UI', 9), foreground='#7f8c8d').pack(anchor=tk.W)
            value_label = ttk.Label(stat_frame, text=value, font=('Segoe UI', 14, 'bold'),
                                   foreground=self.primary_color)
            value_label.pack(anchor=tk.W)
            if label == "Action": self.action_label = value_label
            elif label == "Utility": self.utility_label = value_label
            elif label == "Collisions": self.collision_label = value_label
        
        weights_card = ttk.LabelFrame(left_panel, text="⚖️ Utility Weights", padding="15")
        weights_card.pack(fill=tk.X, pady=(0, 15))
        
        weights = [
            ("Collision", "collision", -2000, 0, self.danger_color),
            ("Waiting", "waiting", -50, 0, self.warning_color),
            ("Traffic Flow", "traffic_flow", 0, 100, self.success_color),
            ("Smoothness", "smoothness", 0, 100, self.secondary_color)
        ]
        
        self.weight_vars = {}
        for i, (label, name, from_val, to_val, color) in enumerate(weights):
            weight_frame = ttk.Frame(weights_card)
            weight_frame.pack(fill=tk.X, pady=8)
            ttk.Label(weight_frame, text=label, font=('Segoe UI', 10), width=15).pack(side=tk.LEFT)
            value_label = ttk.Label(weight_frame, text=str(getattr(self, f"{name}_weight")),
                                   font=('Segoe UI', 10, 'bold'), foreground=color, width=6)
            value_label.pack(side=tk.RIGHT)
            var = tk.IntVar(value=getattr(self, f"{name}_weight"))
            scale = ttk.Scale(weight_frame, from_=from_val, to=to_val, variable=var,
                            length=200, command=lambda v, n=name, l=value_label: self.update_weight(n, v, l))
            scale.pack(side=tk.LEFT, padx=10, fill=tk.X, expand=True)
            self.weight_vars[name] = var
        
        control_card = ttk.LabelFrame(left_panel, text="🎮 Controls", padding="15")
        control_card.pack(fill=tk.X)
        
        button_frame = ttk.Frame(control_card)
        button_frame.pack(fill=tk.X, pady=10)
        
        buttons = [("⏭️ Next Step", self.next_step, self.secondary_color),
                  ("▶️ Run Simulation", self.run_simulation, self.success_color),
                  ("🔄 Reset", self.reset_simulation, '#e67e22'),
                  ("🎲 New Scenario", self.generate_scenario, '#9b59b6')]
        
        for i, (text, command, color) in enumerate(buttons):
            btn = tk.Button(button_frame, text=text, command=command, bg=color, fg='white',
                          font=('Segoe UI', 10, 'bold'), relief='flat', padx=15, pady=10, cursor='hand2')
            btn.grid(row=i//2, column=i%2, padx=5, pady=5, sticky=(tk.W, tk.E))
            btn.bind('<Enter>', lambda e, b=btn: b.configure(bg=self.lighten_color(b.cget('bg'))))
            btn.bind('<Leave>', lambda e, b=btn, c=color: b.configure(bg=c))
        
        button_frame.columnconfigure(0, weight=1)
        button_frame.columnconfigure(1, weight=1)
        
        right_panel = ttk.Frame(main_container)
        right_panel.grid(row=1, column=1, sticky=(tk.W, tk.E, tk.N, tk.S))
        
        intersection_card = ttk.LabelFrame(right_panel, text="🚦 Intersection", padding="15")
        intersection_card.pack(fill=tk.BOTH, expand=True, pady=(0, 15))
        
        self.intersection_canvas = tk.Canvas(intersection_card, width=450, height=450,
                                            bg='#34495e', highlightthickness=0)
        self.intersection_canvas.pack(fill=tk.BOTH, expand=True)
        
        analysis_card = ttk.LabelFrame(right_panel, text="📈 Utility Analysis", padding="15")
        analysis_card.pack(fill=tk.BOTH, expand=True)
        
        self.utility_canvas = tk.Canvas(analysis_card, bg='white', highlightthickness=0)
        self.utility_canvas.pack(fill=tk.BOTH, expand=True)
        
        log_frame = ttk.LabelFrame(main_container, text="📝 Decision Log", padding="10")
        log_frame.grid(row=2, column=0, columnspan=2, sticky=(tk.W, tk.E), pady=(15, 0))
        
        self.log_text = tk.Text(log_frame, height=6, bg='#f8f9fa', fg=self.primary_color,
                               font=('Consolas', 9), relief='flat', wrap=tk.WORD)
        self.log_scroll = ttk.Scrollbar(log_frame, orient="vertical", command=self.log_text.yview)
        self.log_text.configure(yscrollcommand=self.log_scroll.set)
        self.log_text.grid(row=0, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))
        self.log_scroll.grid(row=0, column=1, sticky=(tk.N, tk.S))
        
        log_frame.columnconfigure(0, weight=1)
        log_frame.rowconfigure(0, weight=1)
        main_container.columnconfigure(0, weight=1)
        main_container.columnconfigure(1, weight=2)
        main_container.rowconfigure(1, weight=1)
        
    def lighten_color(self, color):
        if color.startswith('#'):
            rgb = tuple(int(color[i:i+2], 16) for i in (1, 3, 5))
            light_rgb = tuple(min(255, int(c * 1.2)) for c in rgb)
            return f'#{light_rgb[0]:02x}{light_rgb[1]:02x}{light_rgb[2]:02x}'
        return color
    
    def initialize_simulation(self):
        self.generate_scenario()
        self.update_visualization()
        self.draw_utility_bars({})
        self.log_message("Simulation initialized", "INFO")
        
    def generate_scenario(self):
        self.other_cars = []
        self.pedestrians = []
        
        for _ in range(random.randint(2, 4)):
            side = random.choice(["north", "south", "east", "west"])
            if side == "north":
                self.other_cars.append({
                    "x": random.randint(150, 250),
                    "y": random.randint(300, 350),
                    "speed": random.uniform(2, 4),
                    "direction": "south"
                })
            elif side == "south":
                self.other_cars.append({
                    "x": random.randint(150, 250),
                    "y": random.randint(50, 100),
                    "speed": random.uniform(2, 4),
                    "direction": "north"
                })
        
        for _ in range(random.randint(1, 3)):
            self.pedestrians.append({
                "x": random.randint(150, 250),
                "y": random.randint(150, 250),
                "crossing": random.choice([True, False])
            })
        
        self.traffic_light = random.choice(["RED", "GREEN"])
        self.car_x = 50
        self.car_y = 200
        self.car_action = "STOP"
        self.update_visualization()
        self.log_message("Generated new scenario", "SCENARIO")
        
    def calculate_utility(self, action):
        utility = 0
        
        if action == "MOVE":
            new_x = self.car_x + self.car_speed
        elif action == "SLOW":
            new_x = self.car_x + self.car_speed / 2
        else:
            new_x = self.car_x
        
        collision_risk = self.check_collision_risk(new_x)
        utility += self.collision_weight * collision_risk
        
        if action == "STOP":
            utility += self.waiting_weight * 2
        elif action == "SLOW":
            utility += self.waiting_weight
        
        if action == "MOVE" and self.traffic_light == "GREEN":
            utility += self.traffic_flow_weight
        
        if self.car_action == "STOP" and action == "MOVE":
            utility += self.smoothness_weight / 2
        elif self.car_action == "MOVE" and action == "STOP":
            utility -= self.smoothness_weight
        
        return utility
    
    def check_collision_risk(self, x):
        risk = 0
        
        for car in self.other_cars:
            distance = abs(x - car["x"]) + abs(self.car_y - car["y"])
            if distance < self.car_size * 2:
                risk += 1.0
            elif distance < self.car_size * 4:
                risk += 0.5
        
        for ped in self.pedestrians:
            if ped["crossing"]:
                distance = abs(x - ped["x"]) + abs(self.car_y - ped["y"])
                if distance < self.car_size * 3:
                    risk += 2.0
        
        if self.traffic_light == "RED" and x > 150:
            risk += 0.5
        
        return min(risk, 1.0)
    
    def utility_based_decision(self):
        actions = ["STOP", "SLOW", "MOVE"]
        utilities = {}
        
        for action in actions:
            utilities[action] = self.calculate_utility(action)
        
        best_action = max(utilities, key=utilities.get)
        self.utility_score = utilities[best_action]
        
        return best_action, utilities
    
    def next_step(self):
        if self.time_step >= self.max_steps:
            messagebox.showinfo("Complete", "✅ Simulation complete!")
            return
        
        self.time_step += 1
        action, utilities = self.utility_based_decision()
        self.car_action = action
        
        if action == "MOVE":
            self.car_x += self.car_speed
        elif action == "SLOW":
            self.car_x += self.car_speed / 2
        
        self.update_traffic()
        
        if self.check_collision():
            self.collisions += 1
            self.log_message(f"COLLISION detected at step {self.time_step}!", "WARNING")
        
        if action == "STOP":
            self.total_waiting += 1
        
        self.total_utility += self.utility_score
        self.update_display()
        self.update_visualization()
        self.draw_utility_bars(utilities)
        self.log_message(f"Step {self.time_step}: Action={action}, Utility={self.utility_score:.2f}", "STEP")
        
    def update_traffic(self):
        for car in self.other_cars:
            if car["direction"] == "north":
                car["y"] += car["speed"]
                if car["y"] > 400:
                    car["y"] = 0
            else:
                car["y"] -= car["speed"]
                if car["y"] < 0:
                    car["y"] = 400
        
        for ped in self.pedestrians:
            if ped["crossing"]:
                ped["x"] += random.uniform(-3, 3)
                ped["y"] += random.uniform(-3, 3)
        
        if random.random() < 0.1:
            self.traffic_light = "GREEN" if self.traffic_light == "RED" else "RED"
    
    def check_collision(self):
        for car in self.other_cars:
            distance = abs(self.car_x - car["x"]) + abs(self.car_y - car["y"])
            if distance < self.car_size:
                return True
        
        for ped in self.pedestrians:
            if ped["crossing"]:
                distance = abs(self.car_x - ped["x"]) + abs(self.car_y - ped["y"])
                if distance < self.car_size:
                    return True
        
        return False
    
    def update_visualization(self):
        self.intersection_canvas.delete("all")
        self.intersection_canvas.create_rectangle(0, 0, 450, 450, fill='#2c3e50', outline='')
        self.intersection_canvas.create_rectangle(125, 125, 325, 325, outline='#ecf0f1', width=3)
        
        for i in range(0, 450, 40):
            self.intersection_canvas.create_line(i, 0, i, 450, fill='#7f8c8d', width=1, dash=(5, 5))
            self.intersection_canvas.create_line(0, i, 450, i, fill='#7f8c8d', width=1, dash=(5, 5))
        
        color = "#e74c3c" if self.traffic_light == "RED" else "#2ecc71"
        self.intersection_canvas.create_rectangle(380, 350, 390, 430, fill='#95a5a6', outline='')
        self.intersection_canvas.create_oval(370, 330, 400, 360, fill=color, outline='white', width=2)
        self.intersection_canvas.create_text(385, 310, text=self.traffic_light, font=("Arial", 10, "bold"), fill='white')
        
        self.intersection_canvas.create_rectangle(
            self.car_x, self.car_y,
            self.car_x + self.car_size, self.car_y + self.car_size,
            fill="#f1c40f", outline="white", width=2
        )
        
        action_colors = {"STOP": "#e74c3c", "SLOW": "#f39c12", "MOVE": "#2ecc71"}
        self.intersection_canvas.create_oval(
            self.car_x + self.car_size//2 - 5, self.car_y - 20,
            self.car_x + self.car_size//2 + 5, self.car_y - 10,
            fill=action_colors.get(self.car_action, "#e74c3c"), outline="white"
        )
        
        for car in self.other_cars:
            self.intersection_canvas.create_rectangle(
                car["x"], car["y"],
                car["x"] + self.car_size, car["y"] + self.car_size,
                fill="#3498db", outline="white", width=1
            )
        
        for ped in self.pedestrians:
            color = "#e74c3c" if ped["crossing"] else "#2ecc71"
            self.intersection_canvas.create_oval(
                ped["x"] - 10, ped["y"] - 10,
                ped["x"] + 10, ped["y"] + 10,
                fill=color, outline="white", width=1
            )
    
    def draw_utility_bars(self, utilities):
        self.utility_canvas.delete("all")
        
        if not utilities:
            return
        
        self.utility_canvas.create_text(225, 20, text="Utility Values for Each Action", 
                                       font=("Segoe UI", 12, "bold"), fill=self.primary_color)
        
        actions = list(utilities.keys())
        max_util = max(abs(u) for u in utilities.values()) if utilities else 1
        max_util = max(max_util, 1)
        
        bar_width = 60
        spacing = 40
        start_x = 50
        
        for i, (action, util) in enumerate(utilities.items()):
            x = start_x + i * (bar_width + spacing)
            height = abs(util) * 150 / max_util
            if util >= 0:
                y = 200 - height
                color = "#2ecc71"
            else:
                y = 200
                color = "#e74c3c"
                height = min(height, 200)
            
            for j in range(int(height)):
                shade = 0.9 - (j / height) * 0.3
                shade_color = self.adjust_color_brightness(color, shade)
                self.utility_canvas.create_line(x, y + j, x + bar_width, y + j, fill=shade_color)
            
            self.utility_canvas.create_rectangle(x, y, x + bar_width, 200, outline=self.primary_color, width=1)
            self.utility_canvas.create_text(x + bar_width/2, y - 15, text=f"{util:.1f}", 
                                          font=("Segoe UI", 10, "bold"), fill=self.primary_color)
            self.utility_canvas.create_text(x + bar_width/2, 220, text=action, 
                                          font=("Segoe UI", 10, "bold"), fill=self.primary_color)
        
        if utilities:
            best_action = max(utilities, key=utilities.get)
            i = list(utilities.keys()).index(best_action)
            x = start_x + i * (bar_width + spacing)
            self.draw_star(self.utility_canvas, x + bar_width/2, 250, 15, "#f1c40f")
            self.utility_canvas.create_text(x + bar_width/2, 280, text=f"Best: {best_action}", 
                                          font=("Segoe UI", 11, "bold"), fill="#2c3e50")
    
    def draw_star(self, canvas, x, y, size, color):
        points = []
        for i in range(10):
            angle = math.pi / 2 + i * math.pi / 5
            r = size if i % 2 == 0 else size / 2
            points.append(x + r * math.cos(angle))
            points.append(y - r * math.sin(angle))
        canvas.create_polygon(points, fill=color, outline=self.primary_color, width=1)
    
    def adjust_color_brightness(self, color, factor):
        if color.startswith('#'):
            rgb = tuple(int(color[i:i+2], 16) for i in (1, 3, 5))
            new_rgb = tuple(min(255, int(c * factor)) for c in rgb)
            return f'#{new_rgb[0]:02x}{new_rgb[1]:02x}{new_rgb[2]:02x}'
        return color
    
    def update_weight(self, name, value, label):
        weight = self.weight_vars[name].get()
        setattr(self, f"{name}_weight", weight)
        label.config(text=str(weight))
        self.log_message(f"Updated {name} weight to {weight}", "SETTING")
    
    def update_display(self):
        self.action_label.config(text=self.car_action)
        self.utility_label.config(text=f"{self.utility_score:.2f}")
        self.collision_label.config(text=str(self.collisions))
        action_colors = {"STOP": self.danger_color, "SLOW": self.warning_color, "MOVE": self.success_color}
        self.action_label.config(foreground=action_colors.get(self.car_action, self.primary_color))
    
    def run_simulation(self):
        for _ in range(self.max_steps - self.time_step):
            self.next_step()
            self.root.update()
            time.sleep(0.1)
    
    def reset_simulation(self):
        self.time_step = 0
        self.collisions = 0
        self.total_waiting = 0
        self.total_utility = 0
        self.car_x = 50
        self.car_y = 200
        self.car_action = "STOP"
        self.generate_scenario()
        self.log_message("Simulation reset", "INFO")
    
    def log_message(self, message, msg_type="INFO"):
        timestamp = time.strftime("%H:%M:%S")
        colors = {
            "INFO": "#3498db",
            "STEP": "#9b59b6",
            "SCENARIO": "#1abc9c",
            "SETTING": "#f39c12",
            "WARNING": "#e67e22",
            "ERROR": "#e74c3c"
        }
        color = colors.get(msg_type, "#7f8c8d")
        self.log_text.insert(tk.END, f"[{timestamp}] ", "timestamp")
        self.log_text.insert(tk.END, f"{message}\n", msg_type)
        self.log_text.tag_configure("timestamp", foreground="#95a5a6")
        self.log_text.tag_configure(msg_type, foreground=color)
        self.log_text.see(tk.END)

if __name__ == "__main__":
    root = tk.Tk()
    app = SelfDrivingCarAgent(root)
    root.mainloop()