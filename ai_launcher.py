import tkinter as tk
from tkinter import ttk
import subprocess
import sys

class AIAgentsLauncher:
    def __init__(self, root):
        self.root = root
        self.root.title("🤖 AI Agents Launcher")
        self.root.geometry("700x500")
        
        self.bg_color = '#f8f9fa'
        self.card_bg = '#ffffff'
        self.primary_color = '#2c3e50'
        self.secondary_color = '#3498db'
        
        self.root.configure(bg=self.bg_color)
        self.center_window(700, 500)
        self.setup_gui()
        
    def center_window(self, width, height):
        screen_width = self.root.winfo_screenwidth()
        screen_height = self.root.winfo_screenheight()
        center_x = int(screen_width/2 - width/2)
        center_y = int(screen_height/2 - height/2)
        self.root.geometry(f'{width}x{height}+{center_x}+{center_y}')
        
    def setup_gui(self):
        main_container = ttk.Frame(self.root, padding="40")
        main_container.grid(row=0, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))
        
        title_frame = ttk.Frame(main_container)
        title_frame.pack(pady=(0, 20))
        
        ttk.Label(title_frame, text="🤖 AI Agents Launcher",
                 font=("Segoe UI", 24, "bold"), foreground=self.primary_color).pack()
        
        ttk.Label(title_frame, text="Select an AI Agent to run",
                 font=("Segoe UI", 12), foreground="#7f8c8d").pack(pady=(5, 0))
        
        selection_frame = ttk.Frame(main_container)
        selection_frame.pack(fill=tk.BOTH, expand=True)
        
        agents = [
            ("🏠 Smart Home Agent", "Model-Based Reflex Agent for temperature control", "ai_smart_home.py"),
            ("🚗 Self-Driving Car", "Utility-Based Agent for intersection decisions", "ai_self_driving_car.py"),
            ("🔍 Uniform Cost Search", "Pathfinding algorithm with visualization", "ai_uniform_cost.py")
        ]
        
        for title, desc, filename in agents:
            agent_card = tk.Frame(selection_frame, bg=self.card_bg, relief='solid', borderwidth=1)
            agent_card.pack(fill=tk.X, pady=(0, 10))
            
            content_frame = ttk.Frame(agent_card, padding="15")
            content_frame.pack(fill=tk.X)
            
            header_frame = ttk.Frame(content_frame)
            header_frame.pack(fill=tk.X, pady=(0, 5))
            
            ttk.Label(header_frame, text=title.split()[0], font=("Segoe UI", 14)).pack(side=tk.LEFT)
            title_text = ' '.join(title.split()[1:])
            ttk.Label(header_frame, text=title_text, font=("Segoe UI", 12, "bold"),
                     foreground=self.secondary_color).pack(side=tk.LEFT, padx=(5, 0))
            
            ttk.Label(content_frame, text=desc, font=("Segoe UI", 10),
                     foreground="#7f8c8d", wraplength=500, justify=tk.LEFT).pack(anchor=tk.W, pady=(0, 10))
            
            btn = tk.Button(content_frame, text="Launch", command=lambda f=filename: self.launch_agent(f),
                          bg=self.secondary_color, fg='white', font=("Segoe UI", 10, "bold"),
                          relief='flat', padx=20, pady=8, cursor='hand2')
            btn.pack(anchor=tk.E)
            
            btn.bind('<Enter>', lambda e, b=btn: b.configure(bg=self.lighten_color(b.cget('bg'))))
            btn.bind('<Leave>', lambda e, b=btn: b.configure(bg=self.secondary_color))
        
        main_container.columnconfigure(0, weight=1)
        main_container.rowconfigure(0, weight=1)
        
    def lighten_color(self, color):
        if color.startswith('#'):
            rgb = tuple(int(color[i:i+2], 16) for i in (1, 3, 5))
            light_rgb = tuple(min(255, int(c * 1.2)) for c in rgb)
            return f'#{light_rgb[0]:02x}{light_rgb[1]:02x}{light_rgb[2]:02x}'
        return color
    
    def launch_agent(self, filename):
        try:
            subprocess.Popen([sys.executable, filename])
        except Exception as e:
            print(f"Error launching {filename}: {e}")

if __name__ == "__main__":
    root = tk.Tk()
    app = AIAgentsLauncher(root)
    root.mainloop()