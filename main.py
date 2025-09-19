import tkinter as tk
from tkinter import ttk, messagebox
import queue
import heapq
import time

class MazeSolver:
    def __init__(self):
        self.rows = 10
        self.cols = 10
        self.grid = [[0 for _ in range(self.cols)] for _ in range(self.rows)]
        self.start = None
        self.goal = []
        self.window = tk.Tk()
        self.window.title("Maze Solver")
        self.style = ttk.Style()
        self.style.theme_use("clam")
        self.init_styles()
        self.buttons = [[None for _ in range(self.cols)] for _ in range(self.rows)]
        self.selected_mode = "start"
        self.init_gui()

    def init_styles(self):
        self.style.configure("Custom.TButton", background="white", relief="flat")
        self.style.configure("Start.TButton", background="green")
        self.style.configure("Goal.TButton", background="blue")
        self.style.configure("Obstacle.TButton", background="black")
        self.style.configure("Path.TButton", background="red")
        self.style.configure("Explored.TButton", background="orange")

    def init_gui(self):
        frame = ttk.Frame(self.window, padding="10")
        frame.pack()

        for r in range(self.rows):
            for c in range(self.cols):
                btn = ttk.Button(frame, width=3, style="Custom.TButton")
                btn.configure(command=lambda r=r, c=c: self.on_cell_click(r, c))
                btn.grid(row=r, column=c, padx=1, pady=1)
                self.buttons[r][c] = btn

        control_frame = ttk.Frame(self.window, padding="10")
        control_frame.pack()

        ttk.Button(control_frame, text="Set Start", command=lambda: self.set_mode("start")).pack(side=tk.LEFT, padx=5)
        ttk.Button(control_frame, text="Set Goal", command=lambda: self.set_mode("goal")).pack(side=tk.LEFT, padx=5)
        ttk.Button(control_frame, text="Set Obstacle", command=lambda: self.set_mode("obstacle")).pack(side=tk.LEFT, padx=5)
        ttk.Button(control_frame, text="Solve BFS", command=lambda: self.solve(self.bfs)).pack(side=tk.LEFT, padx=5)
        ttk.Button(control_frame, text="Solve DFS", command=lambda: self.solve(self.dfs)).pack(side=tk.LEFT, padx=5)
        ttk.Button(control_frame, text="Solve A*", command=lambda: self.solve(self.astar)).pack(side=tk.LEFT, padx=5)
        ttk.Button(control_frame, text="Clear", command=self.clear_grid).pack(side=tk.LEFT, padx=5)

    def set_mode(self, mode):
        self.selected_mode = mode

    def on_cell_click(self, r, c):
        if self.selected_mode == "start":
            if self.start:
                sr, sc = self.start
                self.buttons[sr][sc].configure(style="Custom.TButton")
            self.start = (r, c)
            self.buttons[r][c].configure(style="Start.TButton")

        elif self.selected_mode == "goal":
            if (r, c) not in self.goal:
                self.goal.append((r, c))
                self.buttons[r][c].configure(style="Goal.TButton")

        elif self.selected_mode == "obstacle":
            if self.grid[r][c] == 0 and (r, c) != self.start and (r, c) not in self.goal:
                self.grid[r][c] = 1
                self.buttons[r][c].configure(style="Obstacle.TButton")

    def solve(self, algorithm):
        if not self.start or not self.goal:
            messagebox.showerror("Error", "Please set a start and at least one goal point.")
            return

        self.clear_visuals()
        path, explored = algorithm()
        self.visualize_path(path, explored)

    def bfs(self):
        start = self.start
        goals = set(self.goal)
        q = queue.Queue()
        q.put((start, [start]))
        visited = set()
        explored = []

        while not q.empty():
            current, path = q.get()
            explored.append(current)

            r, c = current
            if current != self.start and current not in goals:
                self.buttons[r][c].configure(style="Explored.TButton")
                self.window.update()
                time.sleep(0.05)

            if current in goals:
                return path, explored

            if current in visited:
                continue

            visited.add(current)
            for neighbor in self.get_neighbors(current):
                if neighbor not in visited:
                    q.put((neighbor, path + [neighbor]))

        return [], explored

    def dfs(self):
        start = self.start
        goals = set(self.goal)
        stack = [(start, [start])]
        visited = set()
        explored = []

        while stack:
            current, path = stack.pop()
            explored.append(current)

            r, c = current
            if current != self.start and current not in goals:
                self.buttons[r][c].configure(style="Explored.TButton")
                self.window.update()
                time.sleep(0.05)

            if current in goals:
                return path, explored

            if current in visited:
                continue

            visited.add(current)
            for neighbor in self.get_neighbors(current):
                if neighbor not in visited:
                    stack.append((neighbor, path + [neighbor]))

        return [], explored

    def astar(self):
        start = self.start
        goals = set(self.goal)
        open_set = []
        heapq.heappush(open_set, (0, start, [start]))
        g_cost = {start: 0}
        explored = []

        while open_set:
            _, current, path = heapq.heappop(open_set)
            explored.append(current)

            r, c = current
            if current != self.start and current not in goals:
                self.buttons[r][c].configure(style="Explored.TButton")
                self.window.update()
                time.sleep(0.05)

            if current in goals:
                return path, explored

            for neighbor in self.get_neighbors(current):
                tentative_g = g_cost[current] + 1

                if neighbor not in g_cost or tentative_g < g_cost[neighbor]:
                    g_cost[neighbor] = tentative_g
                    f_cost = tentative_g + self.heuristic(neighbor, goals)
                    heapq.heappush(open_set, (f_cost, neighbor, path + [neighbor]))

        return [], explored

    def heuristic(self, node, goals):
        return min(abs(node[0] - g[0]) + abs(node[1] - g[1]) for g in goals)

    def get_neighbors(self, node):
        r, c = node
        directions = [(0, 1), (1, 0), (0, -1), (-1, 0)]
        neighbors = []

        for dr, dc in directions:
            nr, nc = r + dr, c + dc
            if 0 <= nr < self.rows and 0 <= nc < self.cols and self.grid[nr][nc] == 0:
                neighbors.append((nr, nc))

        return neighbors

    def visualize_path(self, path, explored):
        for r, c in explored:
            if (r, c) not in path and (r, c) != self.start and (r, c) not in self.goal:
                self.buttons[r][c].configure(style="Explored.TButton")
                self.window.update()
                time.sleep(0.01)

        for r, c in path:
            if (r, c) != self.start and (r, c) not in self.goal:
                self.buttons[r][c].configure(style="Path.TButton")
                self.window.update()
                time.sleep(0.05)

    def clear_grid(self):
        self.grid = [[0 for _ in range(self.cols)] for _ in range(self.rows)]
        self.start = None
        self.goal = []
        for r in range(self.rows):
            for c in range(self.cols):
                self.buttons[r][c].configure(style="Custom.TButton")

    def clear_visuals(self):
        for r in range(self.rows):
            for c in range(self.cols):
                if self.buttons[r][c].cget("style") in ["Path.TButton", "Explored.TButton"]:
                    self.buttons[r][c].configure(style="Custom.TButton")

if __name__ == "__main__":
    app = MazeSolver()
    app.window.mainloop()
