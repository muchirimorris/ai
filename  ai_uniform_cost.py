import tkinter as tk
from tkinter import ttk, messagebox
import heapq
import math

class UniformCostAlgorithm:
    def __init__(self, root):
        self.root = root
        self.root.title("🔍 Uniform Cost Search Algorithm")
        self.root.geometry("1300x900")
        
        self.setup_styles()
        
        self.graph = {}
        self.nodes = []
        self.edges = []
        self.start_node = None
        self.goal_node = None
        self.path = []
        self.total_cost = 0
        
        self.setup_gui()
        self.create_default_graph()
        
    def setup_styles(self):
        self.bg_color = '#f8f9fa'
        self.card_bg = '#ffffff'
        self.primary_color = '#2c3e50'
        self.secondary_color = '#3498db'
        self.path_color = '#2ecc71'
        self.start_color = '#f1c40f'
        self.goal_color = '#e74c3c'
        self.root.configure(bg=self.bg_color)
        
    def setup_gui(self):
        main_container = ttk.Frame(self.root, padding="20")
        main_container.grid(row=0, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))
        
        header_frame = ttk.Frame(main_container)
        header_frame.grid(row=0, column=0, columnspan=2, sticky=(tk.W, tk.E), pady=(0, 20))
        
        ttk.Label(header_frame, text="🔍 Uniform Cost Search Algorithm", style='Title.TLabel').pack(side=tk.LEFT)
        ttk.Label(header_frame, text="Optimal Path Finding", font=('Segoe UI', 11),
                 foreground='#7f8c8d').pack(side=tk.LEFT, padx=(10, 0))
        
        left_panel = ttk.Frame(main_container)
        left_panel.grid(row=1, column=0, sticky=(tk.W, tk.E, tk.N, tk.S), padx=(0, 20))
        
        controls_card = ttk.LabelFrame(left_panel, text="🛠️ Graph Controls", padding="15")
        controls_card.pack(fill=tk.X, pady=(0, 15))
        
        node_frame = ttk.LabelFrame(controls_card, text="➕ Add Node", padding="10")
        node_frame.pack(fill=tk.X, pady=(0, 10))
        
        ttk.Label(node_frame, text="Node Name:").grid(row=0, column=0, padx=(0, 5), pady=5, sticky=tk.W)
        self.node_name = tk.StringVar()
        node_entry = ttk.Entry(node_frame, textvariable=self.node_name, width=12)
        node_entry.grid(row=0, column=1, padx=5, pady=5)
        
        add_node_btn = tk.Button(node_frame, text="Add Node", command=self.add_node,
                                bg=self.secondary_color, fg='white', font=('Segoe UI', 9, 'bold'),
                                relief='flat', padx=10, pady=5, cursor='hand2')
        add_node_btn.grid(row=0, column=2, padx=5, pady=5)
        
        edge_frame = ttk.LabelFrame(controls_card, text="🔗 Add Edge", padding="10")
        edge_frame.pack(fill=tk.X, pady=(0, 10))
        
        ttk.Label(edge_frame, text="From:").grid(row=0, column=0, padx=(0, 5), pady=5, sticky=tk.W)
        self.edge_from = tk.StringVar()
        self.from_combo = ttk.Combobox(edge_frame, textvariable=self.edge_from, width=8, state="readonly")
        self.from_combo.grid(row=0, column=1, padx=5, pady=5)
        
        ttk.Label(edge_frame, text="To:").grid(row=0, column=2, padx=(5, 5), pady=5, sticky=tk.W)
        self.edge_to = tk.StringVar()
        self.to_combo = ttk.Combobox(edge_frame, textvariable=self.edge_to, width=8, state="readonly")
        self.to_combo.grid(row=0, column=3, padx=5, pady=5)
        
        ttk.Label(edge_frame, text="Cost:").grid(row=1, column=0, padx=(0, 5), pady=5, sticky=tk.W)
        self.edge_cost = tk.IntVar(value=1)
        cost_entry = ttk.Entry(edge_frame, textvariable=self.edge_cost, width=8)
        cost_entry.grid(row=1, column=1, padx=5, pady=5)
        
        add_edge_btn = tk.Button(edge_frame, text="Add Edge", command=self.add_edge,
                                bg=self.secondary_color, fg='white', font=('Segoe UI', 9, 'bold'),
                                relief='flat', padx=10, pady=5, cursor='hand2')
        add_edge_btn.grid(row=1, column=2, columnspan=2, padx=5, pady=5)
        
        search_card = ttk.LabelFrame(controls_card, text="🔍 Search Settings", padding="10")
        search_card.pack(fill=tk.X)
        
        ttk.Label(search_card, text="Start Node:").grid(row=0, column=0, padx=(0, 5), pady=5, sticky=tk.W)
        self.start_var = tk.StringVar()
        self.start_combo = ttk.Combobox(search_card, textvariable=self.start_var, width=12, state="readonly")
        self.start_combo.grid(row=0, column=1, padx=5, pady=5)
        
        ttk.Label(search_card, text="Goal Node:").grid(row=1, column=0, padx=(0, 5), pady=5, sticky=tk.W)
        self.goal_var = tk.StringVar()
        self.goal_combo = ttk.Combobox(search_card, textvariable=self.goal_var, width=12, state="readonly")
        self.goal_combo.grid(row=1, column=1, padx=5, pady=5)
        
        action_card = ttk.LabelFrame(left_panel, text="🚀 Actions", padding="15")
        action_card.pack(fill=tk.X, pady=(0, 15))
        
        button_frame = ttk.Frame(action_card)
        button_frame.pack(fill=tk.X)
        
        buttons = [("🔍 Run Uniform Cost", self.run_uniform_cost, self.secondary_color),
                  ("🗑️ Clear Graph", self.clear_graph, '#e74c3c'),
                  ("🔄 Reset Search", self.reset_search, '#f39c12')]
        
        for i, (text, command, color) in enumerate(buttons):
            btn = tk.Button(button_frame, text=text, command=command, bg=color, fg='white',
                          font=('Segoe UI', 10, 'bold'), relief='flat', padx=15, pady=10, cursor='hand2')
            btn.pack(fill=tk.X, pady=5)
            btn.bind('<Enter>', lambda e, b=btn: b.configure(bg=self.lighten_color(b.cget('bg'))))
            btn.bind('<Leave>', lambda e, b=btn, c=color: b.configure(bg=c))
        
        results_card = ttk.LabelFrame(left_panel, text="📊 Results", padding="15")
        results_card.pack(fill=tk.X)
        
        self.path_label = ttk.Label(results_card, text="Path: None", font=('Segoe UI', 11), wraplength=250)
        self.path_label.pack(anchor=tk.W, pady=(0, 10))
        
        self.cost_label = ttk.Label(results_card, text="Total Cost: 0", font=('Segoe UI', 14, 'bold'),
                                   foreground=self.primary_color)
        self.cost_label.pack(anchor=tk.W)
        
        legend_frame = ttk.Frame(results_card)
        legend_frame.pack(fill=tk.X, pady=(15, 0))
        
        legend_items = [("Start", self.start_color), ("Goal", self.goal_color),
                       ("Path", self.path_color), ("Normal", "#3498db")]
        
        for text, color in legend_items:
            item_frame = ttk.Frame(legend_frame)
            item_frame.pack(anchor=tk.W, pady=2)
            canvas = tk.Canvas(item_frame, width=20, height=20, bg=self.card_bg, highlightthickness=0)
            canvas.pack(side=tk.LEFT)
            canvas.create_oval(2, 2, 18, 18, fill=color, outline=self.primary_color)
            ttk.Label(item_frame, text=text, font=('Segoe UI', 9)).pack(side=tk.LEFT, padx=5)
        
        right_panel = ttk.Frame(main_container)
        right_panel.grid(row=1, column=1, sticky=(tk.W, tk.E, tk.N, tk.S))
        
        graph_card = ttk.LabelFrame(right_panel, text="📊 Graph Visualization", padding="15")
        graph_card.pack(fill=tk.BOTH, expand=True, pady=(0, 15))
        
        self.graph_canvas = tk.Canvas(graph_card, bg='white', highlightthickness=0)
        self.graph_canvas.pack(fill=tk.BOTH, expand=True)
        
        process_card = ttk.LabelFrame(right_panel, text="📝 Search Process", padding="10")
        process_card.pack(fill=tk.BOTH, expand=True)
        
        self.process_text = tk.Text(process_card, height=8, bg='#f8f9fa', fg=self.primary_color,
                                   font=('Consolas', 9), relief='flat')
        self.process_scroll = ttk.Scrollbar(process_card, orient="vertical", command=self.process_text.yview)
        self.process_text.configure(yscrollcommand=self.process_scroll.set)
        self.process_text.grid(row=0, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))
        self.process_scroll.grid(row=0, column=1, sticky=(tk.N, tk.S))
        
        process_card.columnconfigure(0, weight=1)
        process_card.rowconfigure(0, weight=1)
        main_container.columnconfigure(0, weight=1)
        main_container.columnconfigure(1, weight=2)
        main_container.rowconfigure(1, weight=1)
        
    def lighten_color(self, color):
        if color.startswith('#'):
            rgb = tuple(int(color[i:i+2], 16) for i in (1, 3, 5))
            light_rgb = tuple(min(255, int(c * 1.2)) for c in rgb)
            return f'#{light_rgb[0]:02x}{light_rgb[1]:02x}{light_rgb[2]:02x}'
        return color
    
    def create_default_graph(self):
        self.graph = {
            'A': [('B', 4), ('C', 2)],
            'B': [('A', 4), ('D', 5), ('E', 12)],
            'C': [('A', 2), ('D', 2), ('F', 3)],
            'D': [('B', 5), ('C', 2), ('E', 3), ('F', 6)],
            'E': [('B', 12), ('D', 3), ('G', 7)],
            'F': [('C', 3), ('D', 6), ('G', 1)],
            'G': [('E', 7), ('F', 1)]
        }
        
        self.nodes = list(self.graph.keys())
        self.start_var.set('A')
        self.goal_var.set('G')
        self.start_node = 'A'
        self.goal_node = 'G'
        
        self.extract_edges()
        self.update_comboboxes()
        self.draw_graph()
        
    def extract_edges(self):
        self.edges = []
        for node, neighbors in self.graph.items():
            for neighbor, cost in neighbors:
                if not any((node == e[0] and neighbor == e[1]) or (node == e[1] and neighbor == e[0]) for e in self.edges):
                    self.edges.append((node, neighbor, cost))
    
    def add_node(self):
        name = self.node_name.get().strip().upper()
        if name and name not in self.nodes:
            self.nodes.append(name)
            self.graph[name] = []
            self.update_comboboxes()
            self.draw_graph()
            self.log_process(f"➕ Added node: {name}", "ADD")
            self.node_name.set("")
    
    def add_edge(self):
        from_node = self.edge_from.get().strip().upper()
        to_node = self.edge_to.get().strip().upper()
        cost = self.edge_cost.get()
        
        if from_node in self.nodes and to_node in self.nodes and cost > 0:
            if to_node not in [n for n, _ in self.graph[from_node]]:
                self.graph[from_node].append((to_node, cost))
            if from_node not in [n for n, _ in self.graph[to_node]]:
                self.graph[to_node].append((from_node, cost))
            
            self.extract_edges()
            self.draw_graph()
            self.log_process(f"🔗 Added edge: {from_node} → {to_node} (cost: {cost})", "ADD")
            self.edge_from.set('')
            self.edge_to.set('')
            self.edge_cost.set(1)
    
    def update_comboboxes(self):
        node_list = self.nodes
        self.start_combo['values'] = node_list
        self.goal_combo['values'] = node_list
        self.from_combo['values'] = node_list
        self.to_combo['values'] = node_list
    
    def uniform_cost_search(self):
        if not self.start_node or not self.goal_node:
            return None, 0
        
        frontier = []
        heapq.heappush(frontier, (0, self.start_node, [self.start_node]))
        explored = set()
        
        self.log_process(f"🚀 Starting Uniform Cost Search from {self.start_node} to {self.goal_node}", "START")
        self.log_process(f"📊 Initial frontier: {[(cost, node) for cost, node, _ in frontier]}", "INFO")
        
        step = 1
        
        while frontier:
            cost, node, path = heapq.heappop(frontier)
            
            self.log_process(f"\n📌 Step {step}:", "STEP")
            self.log_process(f"   Expanding: {node} (path cost: {cost})", "EXPAND")
            self.log_process(f"   Current path: {' → '.join(path)}", "PATH")
            
            if node == self.goal_node:
                self.log_process(f"🎯 GOAL FOUND! Total cost: {cost}", "SUCCESS")
                return path, cost
            
            explored.add(node)
            
            for neighbor, edge_cost in self.graph.get(node, []):
                if neighbor not in explored:
                    new_cost = cost + edge_cost
                    new_path = path + [neighbor]
                    heapq.heappush(frontier, (new_cost, neighbor, new_path))
                    self.log_process(f"   Adding {neighbor} to frontier (cost: {new_cost})", "ADD")
            
            frontier_list = [(c, n) for c, n, _ in frontier]
            if frontier_list:
                self.log_process(f"   New frontier: {frontier_list}", "FRONTIER")
            step += 1
        
        self.log_process("❌ No path found!", "ERROR")
        return None, 0
    
    def run_uniform_cost(self):
        self.start_node = self.start_var.get()
        self.goal_node = self.goal_var.get()
        
        if not self.start_node or not self.goal_node:
            messagebox.showerror("Error", "❌ Please select start and goal nodes")
            return
        
        if self.start_node == self.goal_node:
            messagebox.showerror("Error", "❌ Start and goal nodes cannot be the same")
            return
        
        self.process_text.delete(1.0, tk.END)
        
        path, cost = self.uniform_cost_search()
        
        if path:
            self.path = path
            self.total_cost = cost
            self.cost_label.config(text=f"Total Cost: {cost}")
            self.path_label.config(text=f"Path: {' → '.join(path)}")
            self.draw_graph(highlight_path=True)
            messagebox.showinfo("Success", f"✅ Path found!\n\nCost: {cost}\nPath: {' → '.join(path)}")
        else:
            self.cost_label.config(text="Total Cost: No path found")
            self.path_label.config(text="Path: None")
            messagebox.showinfo("No Path", "❌ No path found between selected nodes")
    
    def draw_graph(self, highlight_path=False):
        self.graph_canvas.delete("all")
        
        if not self.nodes:
            return
        
        canvas_width = self.graph_canvas.winfo_width()
        canvas_height = self.graph_canvas.winfo_height()
        
        if canvas_width < 100 or canvas_height < 100:
            canvas_width = 600
            canvas_height = 400
        
        center_x, center_y = canvas_width // 2, canvas_height // 2
        radius = min(canvas_width, canvas_height) // 3
        node_positions = {}
        
        for i, node in enumerate(self.nodes):
            angle = 2 * math.pi * i / len(self.nodes)
            x = center_x + radius * math.cos(angle)
            y = center_y + radius * math.sin(angle)
            node_positions[node] = (x, y)
        
        for from_node, to_node, cost in self.edges:
            x1, y1 = node_positions[from_node]
            x2, y2 = node_positions[to_node]
            
            in_path = False
            if highlight_path and self.path:
                for i in range(len(self.path)-1):
                    if (self.path[i] == from_node and self.path[i+1] == to_node) or \
                       (self.path[i] == to_node and self.path[i+1] == from_node):
                        in_path = True
                        break
            
            color = self.path_color if in_path else "#95a5a6"
            width = 3 if in_path else 1
            
            self.graph_canvas.create_line(x1, y1, x2, y2, fill=color, width=width)
            
            mid_x = (x1 + x2) / 2
            mid_y = (y1 + y2) / 2
            self.graph_canvas.create_text(mid_x, mid_y, text=str(cost), 
                                         fill="#2c3e50", font=("Segoe UI", 9, "bold"))
        
        for node, (x, y) in node_positions.items():
            if highlight_path and node in self.path:
                color = self.path_color
            elif node == self.start_node:
                color = self.start_color
            elif node == self.goal_node:
                color = self.goal_color
            else:
                color = self.secondary_color
            
            self.graph_canvas.create_oval(x-30, y-30, x+30, y+30, 
                                         fill=color, outline=self.primary_color, width=2)
            
            self.graph_canvas.create_text(x, y, text=node, 
                                         font=("Segoe UI", 12, "bold"),
                                         fill=self.primary_color)
            
            if node == self.start_node:
                self.graph_canvas.create_text(x, y-45, text="START", 
                                             fill=self.primary_color, 
                                             font=("Segoe UI", 9, "bold"))
            elif node == self.goal_node:
                self.graph_canvas.create_text(x, y-45, text="GOAL", 
                                             fill=self.primary_color,
                                             font=("Segoe UI", 9, "bold"))
    
    def clear_graph(self):
        self.graph = {}
        self.nodes = []
        self.edges = []
        self.path = []
        self.total_cost = 0
        self.start_var.set('')
        self.goal_var.set('')
        self.update_comboboxes()
        self.draw_graph()
        self.cost_label.config(text="Total Cost: 0")
        self.path_label.config(text="Path: None")
        self.process_text.delete(1.0, tk.END)
        self.log_process("🗑️ Graph cleared", "RESET")
    
    def reset_search(self):
        self.path = []
        self.total_cost = 0
        self.draw_graph()
        self.cost_label.config(text="Total Cost: 0")
        self.path_label.config(text="Path: None")
        self.process_text.delete(1.0, tk.END)
        self.log_process("🔄 Search reset", "RESET")
    
    def log_process(self, message, msg_type="INFO"):
        colors = {"INFO": "#3498db", "START": "#9b59b6", "STEP": "#2c3e50",
                 "EXPAND": "#e67e22", "PATH": "#2ecc71", "ADD": "#3498db",
                 "FRONTIER": "#f39c12", "SUCCESS": "#27ae60", "ERROR": "#e74c3c",
                 "RESET": "#95a5a6"}
        
        color = colors.get(msg_type, "#7f8c8d")
        self.process_text.insert(tk.END, message + "\n", msg_type)
        self.process_text.tag_configure(msg_type, foreground=color)
        self.process_text.see(tk.END)

if __name__ == "__main__":
    root = tk.Tk()
    app = UniformCostAlgorithm(root)
    root.mainloop()