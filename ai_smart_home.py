import tkinter as tk
from tkinter import ttk, messagebox
import random
import time
import math

class SmartHomeAgent:
    def __init__(self, root):
        self.root = root
        self.root.title("🏠 Smart Home - Model-Based Reflex Agent")
        self.root.geometry("1300x900")
        
        self.setup_styles()
        
        self.current_temp = 22.0
        self.previous_temp = 22.0
        self.temp_trend = "stable"
        self.time_of_day = "morning"
        self.user_preference = 22.0
        self.system_state = "OFF"
        self.heater_on = False
        self.ac_on = False
        self.time_step = 0
        self.max_steps = 20
        
        self.temperature_history = []
        self.system_state_history = []
        self.time_history = []
        self.trend_history = []
        
        self.setup_gui()
        self.initialize_simulation()
        
    def setup_styles(self):
        self.bg_color = '#f0f8ff'
        self.card_bg = '#ffffff'
        self.primary_color = '#2c3e50'
        self.secondary_color = '#3498db'
        self.accent_color = '#e74c3c'
        self.success_color = '#2ecc71'
        
        self.root.configure(bg=self.bg_color)
        
    def setup_gui(self):
        main_container = ttk.Frame(self.root, padding="20")
        main_container.grid(row=0, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))
        
        header_frame = ttk.Frame(main_container)
        header_frame.grid(row=0, column=0, columnspan=2, sticky=(tk.W, tk.E), pady=(0, 20))
        
        ttk.Label(header_frame, text="🏠 Smart Home Heating/Cooling System",
                 font=('Segoe UI', 16, 'bold'), foreground=self.primary_color).pack(side=tk.LEFT)
        
        ttk.Label(header_frame, text="Model-Based Reflex Agent",
                 font=('Segoe UI', 11), foreground='#7f8c8d').pack(side=tk.LEFT, padx=(10, 0))
        
        left_panel = ttk.Frame(main_container)
        left_panel.grid(row=1, column=0, sticky=(tk.W, tk.E, tk.N, tk.S), padx=(0, 10))
        
        status_card = ttk.LabelFrame(left_panel, text="📊 Current Status", padding="15")
        status_card.pack(fill=tk.X, pady=(0, 15))
        
        temp_frame = ttk.Frame(status_card)
        temp_frame.pack(fill=tk.X, pady=5)
        
        self.temp_icon = ttk.Label(temp_frame, text="🌡️", font=('Arial', 14))
        self.temp_icon.pack(side=tk.LEFT, padx=(0, 10))
        
        self.temp_label = ttk.Label(temp_frame, text=f"{self.current_temp:.1f}°C",
                                   font=('Segoe UI', 24, 'bold'), foreground=self.secondary_color)
        self.temp_label.pack(side=tk.LEFT)
        
        state_frame = ttk.Frame(status_card)
        state_frame.pack(fill=tk.X, pady=5)
        
        self.state_icon = ttk.Label(state_frame, text="⚙️", font=('Arial', 12))
        self.state_icon.pack(side=tk.LEFT, padx=(0, 10))
        
        self.state_label = ttk.Label(state_frame, text=f"System: {self.system_state}",
                                    font=('Segoe UI', 12))
        self.state_label.pack(side=tk.LEFT)
        
        trend_frame = ttk.Frame(status_card)
        trend_frame.pack(fill=tk.X, pady=5)
        
        self.trend_icon = ttk.Label(trend_frame, text="📈", font=('Arial', 12))
        self.trend_icon.pack(side=tk.LEFT, padx=(0, 10))
        
        self.trend_label = ttk.Label(trend_frame, text=f"Trend: {self.temp_trend}",
                                    font=('Segoe UI', 12))
        self.trend_label.pack(side=tk.LEFT)
        
        controls_card = ttk.LabelFrame(left_panel, text="🎛️ Controls", padding="15")
        controls_card.pack(fill=tk.X, pady=(0, 15))
        
        pref_frame = ttk.Frame(controls_card)
        pref_frame.pack(fill=tk.X, pady=10)
        
        ttk.Label(pref_frame, text="Preferred Temperature:", font=('Segoe UI', 10)).pack(anchor=tk.W)
        
        self.pref_var = tk.DoubleVar(value=self.user_preference)
        pref_slider_frame = ttk.Frame(pref_frame)
        pref_slider_frame.pack(fill=tk.X, pady=5)
        
        ttk.Label(pref_slider_frame, text="16°C").pack(side=tk.LEFT)
        self.pref_slider = ttk.Scale(pref_slider_frame, from_=16, to=28, variable=self.pref_var,
                                    command=self.update_preference, length=250)
        self.pref_slider.pack(side=tk.LEFT, padx=10)
        ttk.Label(pref_slider_frame, text="28°C").pack(side=tk.LEFT)
        
        self.pref_display = ttk.Label(pref_frame, text=f"{self.user_preference:.1f}°C",
                                     font=('Segoe UI', 14, 'bold'), foreground=self.primary_color)
        self.pref_display.pack(pady=5)
        
        time_frame = ttk.Frame(controls_card)
        time_frame.pack(fill=tk.X, pady=10)
        
        ttk.Label(time_frame, text="Time of Day:", font=('Segoe UI', 10)).pack(anchor=tk.W)
        
        self.time_var = tk.StringVar(value=self.time_of_day)
        time_combo = ttk.Combobox(time_frame, textvariable=self.time_var,
                                 values=["🌅 Morning", "☀️ Afternoon", "🌇 Evening", "🌙 Night"],
                                 state="readonly", font=('Segoe UI', 10), width=15)
        time_combo.pack(anchor=tk.W, pady=5)
        time_combo.bind('<<ComboboxSelected>>', self.update_time_of_day)
        
        button_frame = ttk.Frame(controls_card)
        button_frame.pack(fill=tk.X, pady=15)
        
        buttons = [
            ("⏭️ Next Step", self.next_step, self.secondary_color),
            ("▶️ Run Simulation", self.run_simulation, self.success_color),
            ("🔄 Reset", self.reset_simulation, '#e67e22')
        ]
        
        for text, command, color in buttons:
            btn = tk.Button(button_frame, text=text, command=command,
                          bg=color, fg='white', font=('Segoe UI', 10, 'bold'),
                          relief='flat', padx=15, pady=8, cursor='hand2')
            btn.pack(side=tk.LEFT, padx=5)
            btn.bind('<Enter>', lambda e, b=btn: b.configure(bg=self.lighten_color(b.cget('bg'))))
            btn.bind('<Leave>', lambda e, b=btn, c=color: b.configure(bg=c))
        
        right_panel = ttk.Frame(main_container)
        right_panel.grid(row=1, column=1, sticky=(tk.W, tk.E, tk.N, tk.S))
        
        chart_card = ttk.LabelFrame(right_panel, text="📈 Temperature History", padding="15")
        chart_card.pack(fill=tk.BOTH, expand=True, pady=(0, 15))
        
        self.canvas_width = 600
        self.canvas_height = 300
        self.temp_canvas = tk.Canvas(chart_card, width=self.canvas_width,
                                    height=self.canvas_height, bg='white', highlightthickness=0)
        self.temp_canvas.pack(fill=tk.BOTH, expand=True)
        
        system_card = ttk.LabelFrame(right_panel, text="⚡ System Activity", padding="15")
        system_card.pack(fill=tk.BOTH, expand=True)
        
        self.system_canvas = tk.Canvas(system_card, height=100, bg='white', highlightthickness=0)
        self.system_canvas.pack(fill=tk.BOTH, expand=True)
        
        log_frame = ttk.LabelFrame(main_container, text="📝 System Log", padding="10")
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
        self.temperature_history = [self.current_temp]
        self.system_state_history = [self.system_state]
        self.time_history = [0]
        self.trend_history = [self.temp_trend]
        self.update_display()
        self.draw_plots()
        self.log_message("System initialized", "INFO")
        
    def update_temperature_trend(self):
        if len(self.temperature_history) >= 3:
            recent_change = self.current_temp - self.temperature_history[-2]
            if recent_change > 0.5:
                self.temp_trend = "rising"
                self.trend_icon.config(text="📈")
            elif recent_change < -0.5:
                self.temp_trend = "falling"
                self.trend_icon.config(text="📉")
            else:
                self.temp_trend = "stable"
                self.trend_icon.config(text="➡️")
        else:
            self.temp_trend = "stable"
            self.trend_icon.config(text="➡️")
        self.trend_history.append(self.temp_trend)
        
    def model_based_reflex_agent(self):
        temp_diff = self.current_temp - self.user_preference
        comfort_range = 1.0
        if "Night" in self.time_of_day:
            comfort_range = 0.5
        trend_factor = 0
        if self.temp_trend == "rising":
            trend_factor = 0.5
        elif self.temp_trend == "falling":
            trend_factor = -0.5
            
        if temp_diff > comfort_range + trend_factor:
            if not self.ac_on:
                self.ac_on = True
                self.heater_on = False
                self.system_state = "AC ON"
                self.state_icon.config(text="❄️")
                self.log_message(f"AC activated - Temperature: {self.current_temp:.1f}°C", "ACTION")
        elif temp_diff < -comfort_range + trend_factor:
            if not self.heater_on:
                self.heater_on = True
                self.ac_on = False
                self.system_state = "HEATER ON"
                self.state_icon.config(text="🔥")
                self.log_message(f"Heater activated - Temperature: {self.current_temp:.1f}°C", "ACTION")
        else:
            if self.ac_on or self.heater_on:
                self.ac_on = False
                self.heater_on = False
                self.system_state = "OFF"
                self.state_icon.config(text="⚙️")
                self.log_message(f"System deactivated - Comfortable temperature reached", "INFO")
                
    def simulate_temperature_change(self):
        base_change = random.uniform(-1.5, 1.5)
        time_of_day_clean = self.time_of_day.replace("🌅 ", "").replace("☀️ ", "").replace("🌇 ", "").replace("🌙 ", "")
        if time_of_day_clean == "Morning":
            base_change += random.uniform(0, 0.5)
        elif time_of_day_clean == "Afternoon":
            base_change += random.uniform(0.5, 1.0)
        elif time_of_day_clean == "Evening":
            base_change += random.uniform(-0.5, 0)
        else:
            base_change += random.uniform(-1.0, -0.5)
            
        if self.ac_on:
            base_change -= random.uniform(1.0, 2.0)
        elif self.heater_on:
            base_change += random.uniform(1.0, 2.0)
            
        self.previous_temp = self.current_temp
        self.current_temp += base_change
        self.current_temp = max(15, min(35, self.current_temp))
        
    def next_step(self):
        if self.time_step >= self.max_steps:
            messagebox.showinfo("Simulation Complete", "✅ 20 time steps completed!")
            return
            
        self.time_step += 1
        self.update_temperature_trend()
        self.model_based_reflex_agent()
        self.simulate_temperature_change()
        self.temperature_history.append(self.current_temp)
        self.system_state_history.append(self.system_state)
        self.time_history.append(self.time_step)
        self.update_display()
        self.draw_plots()
        self.log_message(f"Step {self.time_step}: Temperature={self.current_temp:.1f}°C, State={self.system_state}", "STEP")
        
    def run_simulation(self):
        for _ in range(self.max_steps - self.time_step):
            self.next_step()
            self.root.update()
            time.sleep(0.1)
            
    def reset_simulation(self):
        self.time_step = 0
        self.current_temp = 22.0
        self.previous_temp = 22.0
        self.temp_trend = "stable"
        self.system_state = "OFF"
        self.heater_on = False
        self.ac_on = False
        self.state_icon.config(text="⚙️")
        self.trend_icon.config(text="➡️")
        self.initialize_simulation()
        self.log_message("Simulation reset", "INFO")
        
    def draw_plots(self):
        self.temp_canvas.delete("all")
        self.system_canvas.delete("all")
        
        if len(self.temperature_history) < 2:
            return
            
        max_temp = max(self.temperature_history + [self.user_preference])
        min_temp = min(self.temperature_history + [self.user_preference])
        temp_range = max_temp - min_temp if max_temp != min_temp else 1
        
        for i in range(0, 11):
            y = 50 + i * 20
            self.temp_canvas.create_line(50, y, 550, y, fill="#e0e0e0", width=1)
            temp_val = max_temp - (i * temp_range / 10)
            self.temp_canvas.create_text(40, y, text=f"{temp_val:.1f}°C", font=("Segoe UI", 8), fill="#666666")
        
        self.temp_canvas.create_line(50, 250, 550, 250, fill="#666666", width=2)
        self.temp_canvas.create_line(50, 50, 50, 250, fill="#666666", width=2)
        
        for i in range(0, len(self.time_history)):
            x = 50 + (i * 500 / max(1, len(self.time_history)-1))
            self.temp_canvas.create_line(x, 245, x, 255, fill="#666666", width=1)
            if i % 5 == 0:
                self.temp_canvas.create_text(x, 260, text=str(i), font=("Segoe UI", 8), fill="#666666")
        
        points = []
        for i, temp in enumerate(self.temperature_history):
            x = 50 + (i * 500 / max(1, len(self.temperature_history)-1))
            y = 250 - ((temp - min_temp) * 200 / temp_range)
            points.extend([x, y])
            color = "#e74c3c" if temp > self.user_preference + 1 else "#3498db" if temp < self.user_preference - 1 else "#2ecc71"
            self.temp_canvas.create_oval(x-3, y-3, x+3, y+3, fill=color, outline=color)
            
        if len(points) >= 4:
            self.temp_canvas.create_line(points, fill=self.secondary_color, width=3, smooth=True)
            
        pref_y = 250 - ((self.user_preference - min_temp) * 200 / temp_range)
        self.temp_canvas.create_line(50, pref_y, 550, pref_y, fill="#e67e22", dash=(4, 2), width=2)
        self.temp_canvas.create_text(560, pref_y, text=f"Target: {self.user_preference:.1f}°C", 
                                    anchor="w", font=("Segoe UI", 9), fill="#e67e22")
        
        bar_width = 500 / len(self.system_state_history)
        for i, state in enumerate(self.system_state_history):
            x1 = 50 + i * bar_width
            x2 = x1 + bar_width
            if state == "AC ON":
                color = "#3498db"
            elif state == "HEATER ON":
                color = "#e74c3c"
            else:
                color = "#95a5a6"
            self.system_canvas.create_rectangle(x1, 20, x2, 60, fill=color, outline="")
        
        legend_items = [("AC ON", "#3498db"), ("HEATER ON", "#e74c3c"), ("OFF", "#95a5a6")]
        for i, (text, color) in enumerate(legend_items):
            x = 50 + i * 100
            self.system_canvas.create_rectangle(x, 70, x + 15, 85, fill=color, outline="black")
            self.system_canvas.create_text(x + 25, 77, text=text, anchor="w", font=("Segoe UI", 9))
        
    def update_display(self):
        self.temp_label.config(text=f"{self.current_temp:.1f}°C")
        self.state_label.config(text=f"System: {self.system_state}")
        self.trend_label.config(text=f"Trend: {self.temp_trend}")
        self.pref_display.config(text=f"{self.user_preference:.1f}°C")
        temp_diff = abs(self.current_temp - self.user_preference)
        if temp_diff < 0.5:
            color = self.success_color
        elif temp_diff < 1.5:
            color = "#f39c12"
        else:
            color = self.accent_color
        self.temp_label.config(foreground=color)
        
    def update_preference(self, event=None):
        self.user_preference = self.pref_var.get()
        self.pref_display.config(text=f"{self.user_preference:.1f}°C")
        self.draw_plots()
        
    def update_time_of_day(self, event=None):
        self.time_of_day = self.time_var.get()
        self.log_message(f"Time of day changed to: {self.time_of_day.replace('🌅 ', '').replace('☀️ ', '').replace('🌇 ', '').replace('🌙 ', '')}", "SETTING")
        
    def log_message(self, message, msg_type="INFO"):
        timestamp = time.strftime("%H:%M:%S")
        colors = {"INFO": "#3498db", "ACTION": "#2ecc71", "STEP": "#9b59b6", "SETTING": "#f39c12", "ERROR": "#e74c3c"}
        color = colors.get(msg_type, "#7f8c8d")
        self.log_text.insert(tk.END, f"[{timestamp}] ", "timestamp")
        self.log_text.insert(tk.END, f"{message}\n", msg_type)
        self.log_text.tag_configure("timestamp", foreground="#95a5a6")
        self.log_text.tag_configure(msg_type, foreground=color)
        self.log_text.see(tk.END)

if __name__ == "__main__":
    root = tk.Tk()
    app = SmartHomeAgent(root)
    root.mainloop()