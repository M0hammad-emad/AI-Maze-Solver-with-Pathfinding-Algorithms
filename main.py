import itertools
import random
import time
from collections import deque
import heapq
import tkinter as tk
from tkinter import ttk, messagebox


class MazeSolver:
    CELL_SIZE = 34
    MIN_GRID = 5
    MAX_GRID = 28

    COLOR_BG = "#f4f5f7"
    COLOR_GRID_LINE = "#d0d3d8"
    COLOR_EMPTY = "#ffffff"
    COLOR_START = "#27ae60"
    COLOR_GOAL = "#2980b9"
    COLOR_OBSTACLE = "#2c3e50"
    COLOR_PATH = "#e74c3c"
    COLOR_EXPLORED = "#f5b041"

    # Shading used for weighted terrain cells (weight -> color)
    WEIGHT_COLORS = {
        1: "#ffffff",
        2: "#fdebd0",
        3: "#fad7a0",
        4: "#f8c471",
        5: "#f5b041",
        6: "#f39c12",
        7: "#d68910",
        8: "#b9770e",
        9: "#9c640c",
    }

    ALGORITHMS = ["BFS", "DFS", "UCS", "Greedy", "A*"]

    def __init__(self):
        self.rows = 14
        self.cols = 20
        self.start = None
        self.goals = []
        self.obstacles = set()
        self.cost = {}  # (r, c) -> weight (>1), default weight is 1
        self.cell_ids = []
        self.text_ids = []
        self.algo_buttons = []

        self.window = tk.Tk()
        self.window.title("Maze Pathfinding Visualizer")
        self.window.configure(bg=self.COLOR_BG)
        self.window.resizable(False, False)

        self.mode = tk.StringVar(value="start")
        self.weight_value = tk.IntVar(value=5)
        self.speed = tk.IntVar(value=60)  # 1 (slow) - 100 (fast)
        self.density_value = tk.IntVar(value=25)
        self.rows_value = tk.IntVar(value=self.rows)
        self.cols_value = tk.IntVar(value=self.cols)
        self.stats_var = tk.StringVar(value="Set a start, at least one goal, then pick an algorithm.")

        self._build_ui()
        self._draw_grid()

    # ------------------------------------------------------------------ #
    # UI construction
    # ------------------------------------------------------------------ #
    def _build_ui(self):
        style = ttk.Style()
        try:
            style.theme_use("clam")
        except tk.TclError:
            pass

        header = ttk.Frame(self.window, padding=(10, 10, 10, 0))
        header.pack(fill=tk.X)
        ttk.Label(
            header,
            text="Left-click to apply the selected tool. Click-drag paints obstacles/weights continuously.",
            font=("Helvetica", 9),
        ).pack(anchor="w")

        # --- grid size controls ---
        size_frame = ttk.Frame(self.window, padding=(10, 8, 10, 0))
        size_frame.pack(fill=tk.X)
        ttk.Label(size_frame, text="Rows:").pack(side=tk.LEFT)
        ttk.Spinbox(size_frame, from_=self.MIN_GRID, to=self.MAX_GRID, width=4,
                    textvariable=self.rows_value).pack(side=tk.LEFT, padx=(2, 10))
        ttk.Label(size_frame, text="Cols:").pack(side=tk.LEFT)
        ttk.Spinbox(size_frame, from_=self.MIN_GRID, to=self.MAX_GRID, width=4,
                    textvariable=self.cols_value).pack(side=tk.LEFT, padx=(2, 10))
        ttk.Button(size_frame, text="Apply Size", command=self.apply_size).pack(side=tk.LEFT, padx=5)
        ttk.Button(size_frame, text="Reset Grid", command=self.reset_grid).pack(side=tk.LEFT, padx=5)

        ttk.Label(size_frame, text="   Obstacle density %:").pack(side=tk.LEFT, padx=(15, 2))
        ttk.Spinbox(size_frame, from_=0, to=80, width=4,
                    textvariable=self.density_value).pack(side=tk.LEFT)
        ttk.Button(size_frame, text="Random Obstacles", command=self.random_obstacles).pack(side=tk.LEFT, padx=5)

        # --- tool / mode controls ---
        mode_frame = ttk.Frame(self.window, padding=(10, 8, 10, 0))
        mode_frame.pack(fill=tk.X)
        ttk.Label(mode_frame, text="Tool:").pack(side=tk.LEFT)
        for text, value in [("Start", "start"), ("Goal", "goal"), ("Obstacle", "obstacle"),
                             ("Weighted Terrain", "weight"), ("Eraser", "erase")]:
            ttk.Radiobutton(mode_frame, text=text, value=value, variable=self.mode).pack(side=tk.LEFT, padx=4)

        ttk.Label(mode_frame, text="   Weight:").pack(side=tk.LEFT, padx=(10, 2))
        ttk.Spinbox(mode_frame, from_=1, to=9, width=3, textvariable=self.weight_value).pack(side=tk.LEFT)

        ttk.Label(mode_frame, text="   Speed:").pack(side=tk.LEFT, padx=(15, 2))
        ttk.Scale(mode_frame, from_=1, to=100, orient=tk.HORIZONTAL, length=140,
                  variable=self.speed).pack(side=tk.LEFT)

        # --- algorithm buttons ---
        algo_frame = ttk.Frame(self.window, padding=(10, 8, 10, 0))
        algo_frame.pack(fill=tk.X)
        ttk.Label(algo_frame, text="Solve with:").pack(side=tk.LEFT)
        for name in self.ALGORITHMS:
            btn = ttk.Button(algo_frame, text=name, command=lambda n=name: self.solve(n))
            btn.pack(side=tk.LEFT, padx=4)
            self.algo_buttons.append(btn)
        ttk.Button(algo_frame, text="Clear Path", command=self.clear_path_visuals).pack(side=tk.LEFT, padx=(15, 0))

        # --- canvas holder (built in _draw_grid) ---
        self.canvas_holder = ttk.Frame(self.window, padding=10)
        self.canvas_holder.pack()

        # --- legend ---
        legend_frame = ttk.Frame(self.window, padding=(10, 0, 10, 5))
        legend_frame.pack(fill=tk.X)
        legend_items = [
            (self.COLOR_START, "Start"), (self.COLOR_GOAL, "Goal"),
            (self.COLOR_OBSTACLE, "Obstacle"), (self.WEIGHT_COLORS[6], "Weighted terrain"),
            (self.COLOR_EXPLORED, "Explored"), (self.COLOR_PATH, "Path"),
        ]
        for color, label in legend_items:
            swatch = tk.Frame(legend_frame, width=14, height=14, bg=color, relief="solid", borderwidth=1)
            swatch.pack(side=tk.LEFT, padx=(0, 3), pady=2)
            swatch.pack_propagate(False)
            ttk.Label(legend_frame, text=label).pack(side=tk.LEFT, padx=(0, 12))

        # --- stats bar ---
        stats_frame = ttk.Frame(self.window, padding=(10, 0, 10, 10))
        stats_frame.pack(fill=tk.X)
        ttk.Label(stats_frame, textvariable=self.stats_var, font=("Helvetica", 10, "bold")).pack(anchor="w")

    # ------------------------------------------------------------------ #
    # Grid drawing
    # ------------------------------------------------------------------ #
    def _draw_grid(self):
        if getattr(self, "canvas", None) is not None:
            self.canvas.destroy()

        width = self.cols * self.CELL_SIZE
        height = self.rows * self.CELL_SIZE
        self.canvas = tk.Canvas(self.canvas_holder, width=width, height=height,
                                 bg=self.COLOR_BG, highlightthickness=0)
        self.canvas.pack()

        self.cell_ids = [[None] * self.cols for _ in range(self.rows)]
        self.text_ids = [[None] * self.cols for _ in range(self.rows)]

        for r in range(self.rows):
            for c in range(self.cols):
                x1, y1 = c * self.CELL_SIZE, r * self.CELL_SIZE
                x2, y2 = x1 + self.CELL_SIZE, y1 + self.CELL_SIZE
                rect = self.canvas.create_rectangle(
                    x1, y1, x2, y2, fill=self._base_color(r, c), outline=self.COLOR_GRID_LINE
                )
                self.cell_ids[r][c] = rect

        self.canvas.bind("<Button-1>", self.on_click)
        self.canvas.bind("<B1-Motion>", self.on_drag)

    # ------------------------------------------------------------------ #
    # Mouse handling
    # ------------------------------------------------------------------ #
    def _cell_from_event(self, event):
        c = event.x // self.CELL_SIZE
        r = event.y // self.CELL_SIZE
        if 0 <= r < self.rows and 0 <= c < self.cols:
            return r, c
        return None, None

    def on_click(self, event):
        r, c = self._cell_from_event(event)
        if r is not None:
            self._apply_tool(r, c, dragging=False)

    def on_drag(self, event):
        r, c = self._cell_from_event(event)
        if r is not None:
            self._apply_tool(r, c, dragging=True)

    def _apply_tool(self, r, c, dragging):
        mode = self.mode.get()
        pos = (r, c)

        if mode == "start":
            if dragging:
                return
            if self.start is not None:
                self._refresh_cell(*self.start)
            self.start = pos
            if pos in self.goals:
                self.goals.remove(pos)
            self.obstacles.discard(pos)
            self.cost.pop(pos, None)
            self._refresh_cell(r, c)

        elif mode == "goal":
            if dragging or pos == self.start:
                return
            if pos in self.goals:
                self.goals.remove(pos)
            else:
                self.goals.append(pos)
                self.obstacles.discard(pos)
            self._refresh_cell(r, c)

        elif mode == "obstacle":
            if pos == self.start or pos in self.goals:
                return
            if dragging:
                self.obstacles.add(pos)
            else:
                if pos in self.obstacles:
                    self.obstacles.discard(pos)
                else:
                    self.obstacles.add(pos)
            self.cost.pop(pos, None)
            self._refresh_cell(r, c)

        elif mode == "weight":
            if pos == self.start or pos in self.goals or pos in self.obstacles:
                return
            w = self.weight_value.get()
            if w <= 1:
                self.cost.pop(pos, None)
            else:
                self.cost[pos] = w
            self._refresh_cell(r, c)

        elif mode == "erase":
            if pos == self.start:
                self.start = None
            if pos in self.goals:
                self.goals.remove(pos)
            self.obstacles.discard(pos)
            self.cost.pop(pos, None)
            self._refresh_cell(r, c)

    # ------------------------------------------------------------------ #
    # Cell rendering helpers
    # ------------------------------------------------------------------ #
    def _base_color(self, r, c):
        pos = (r, c)
        if pos == self.start:
            return self.COLOR_START
        if pos in self.goals:
            return self.COLOR_GOAL
        if pos in self.obstacles:
            return self.COLOR_OBSTACLE
        w = self.cost.get(pos, 1)
        return self.WEIGHT_COLORS.get(min(max(w, 1), 9), self.WEIGHT_COLORS[9])

    def _refresh_cell(self, r, c):
        self.canvas.itemconfig(self.cell_ids[r][c], fill=self._base_color(r, c))
        self._update_text(r, c)

    def _update_text(self, r, c):
        pos = (r, c)
        if self.text_ids[r][c] is not None:
            self.canvas.delete(self.text_ids[r][c])
            self.text_ids[r][c] = None
        w = self.cost.get(pos)
        if w and w > 1 and pos != self.start and pos not in self.goals and pos not in self.obstacles:
            x = c * self.CELL_SIZE + self.CELL_SIZE // 2
            y = r * self.CELL_SIZE + self.CELL_SIZE // 2
            self.text_ids[r][c] = self.canvas.create_text(
                x, y, text=str(w), fill="#333333", font=("Helvetica", 9, "bold")
            )

    # ------------------------------------------------------------------ #
    # Grid-level actions
    # ------------------------------------------------------------------ #
    def apply_size(self):
        rows = max(self.MIN_GRID, min(self.MAX_GRID, self.rows_value.get()))
        cols = max(self.MIN_GRID, min(self.MAX_GRID, self.cols_value.get()))
        self.rows, self.cols = rows, cols
        self.rows_value.set(rows)
        self.cols_value.set(cols)
        self.start = None
        self.goals = []
        self.obstacles = set()
        self.cost = {}
        self.stats_var.set("Grid resized. Set a start, at least one goal, then pick an algorithm.")
        self._draw_grid()

    def reset_grid(self):
        self.start = None
        self.goals = []
        self.obstacles = set()
        self.cost = {}
        for r in range(self.rows):
            for c in range(self.cols):
                self.canvas.itemconfig(self.cell_ids[r][c], fill=self.COLOR_EMPTY)
                if self.text_ids[r][c] is not None:
                    self.canvas.delete(self.text_ids[r][c])
                    self.text_ids[r][c] = None
        self.stats_var.set("Grid cleared. Set a start, at least one goal, then pick an algorithm.")

    def clear_path_visuals(self):
        for r in range(self.rows):
            for c in range(self.cols):
                self.canvas.itemconfig(self.cell_ids[r][c], fill=self._base_color(r, c))
        self.stats_var.set("Path cleared.")

    def random_obstacles(self):
        density = max(0, min(100, self.density_value.get())) / 100.0
        for r in range(self.rows):
            for c in range(self.cols):
                pos = (r, c)
                if pos == self.start or pos in self.goals:
                    continue
                if random.random() < density:
                    self.obstacles.add(pos)
                    self.cost.pop(pos, None)
                else:
                    self.obstacles.discard(pos)
                self._refresh_cell(r, c)
        self.stats_var.set(f"Generated random obstacles at {int(density * 100)}% density.")

    # ------------------------------------------------------------------ #
    # Graph helpers shared by all algorithms
    # ------------------------------------------------------------------ #
    def get_neighbors(self, node):
        r, c = node
        for dr, dc in ((0, 1), (1, 0), (0, -1), (-1, 0)):
            nr, nc = r + dr, c + dc
            if 0 <= nr < self.rows and 0 <= nc < self.cols and (nr, nc) not in self.obstacles:
                yield (nr, nc)

    def edge_cost(self, node):
        return self.cost.get(node, 1)

    def heuristic(self, node):
        if not self.goals:
            return 0
        r, c = node
        return min(abs(r - gr) + abs(c - gc) for gr, gc in self.goals)

    def _reconstruct(self, came_from, goal):
        if goal is None:
            return []
        path = []
        cur = goal
        while cur is not None:
            path.append(cur)
            cur = came_from[cur]
        path.reverse()
        return path

    def _path_cost(self, path):
        return sum(self.edge_cost(pos) for pos in path[1:]) if path else 0

    # ------------------------------------------------------------------ #
    # Search algorithms
    # Each returns (path, explored_order, total_cost)
    # ------------------------------------------------------------------ #
    def bfs(self):
        """Breadth-First Search: ignores terrain weight, finds the path
        with the fewest cells (unweighted shortest path)."""
        goals = set(self.goals)
        frontier = deque([self.start])
        came_from = {self.start: None}
        explored = []
        goal_found = None

        while frontier:
            current = frontier.popleft()
            explored.append(current)
            if current in goals:
                goal_found = current
                break
            for nb in self.get_neighbors(current):
                if nb not in came_from:
                    came_from[nb] = current
                    frontier.append(nb)

        path = self._reconstruct(came_from, goal_found)
        return path, explored, self._path_cost(path)

    def dfs(self):
        """Depth-First Search: explores as deep as possible before
        backtracking. Not guaranteed to find the shortest or cheapest path."""
        goals = set(self.goals)
        stack = [self.start]
        came_from = {self.start: None}
        visited = set()
        explored = []
        goal_found = None

        while stack:
            current = stack.pop()
            if current in visited:
                continue
            visited.add(current)
            explored.append(current)
            if current in goals:
                goal_found = current
                break
            for nb in self.get_neighbors(current):
                if nb not in visited:
                    if nb not in came_from:
                        came_from[nb] = current
                    stack.append(nb)

        path = self._reconstruct(came_from, goal_found)
        return path, explored, self._path_cost(path)

    def ucs(self):
        """Uniform Cost Search (Dijkstra): expands the cheapest-so-far
        node first, respecting weighted terrain. Guarantees the lowest
        cost path."""
        counter = itertools.count()
        open_heap = [(0, next(counter), self.start)]
        g_cost = {self.start: 0}
        came_from = {self.start: None}
        visited = set()
        explored = []
        goal_found = None

        while open_heap:
            cost, _, current = heapq.heappop(open_heap)
            if current in visited:
                continue
            visited.add(current)
            explored.append(current)
            if current in self.goals:
                goal_found = current
                break
            for nb in self.get_neighbors(current):
                new_cost = g_cost[current] + self.edge_cost(nb)
                if nb not in g_cost or new_cost < g_cost[nb]:
                    g_cost[nb] = new_cost
                    came_from[nb] = current
                    heapq.heappush(open_heap, (new_cost, next(counter), nb))

        path = self._reconstruct(came_from, goal_found)
        total_cost = g_cost.get(goal_found, 0) if goal_found else 0
        return path, explored, total_cost

    def greedy(self):
        """Greedy Best-First Search: always expands the node that looks
        closest to a goal (by heuristic alone), ignoring accumulated
        cost. Fast, but not guaranteed optimal."""
        counter = itertools.count()
        open_heap = [(self.heuristic(self.start), next(counter), self.start)]
        came_from = {self.start: None}
        visited = set()
        explored = []
        goal_found = None

        while open_heap:
            _, _, current = heapq.heappop(open_heap)
            if current in visited:
                continue
            visited.add(current)
            explored.append(current)
            if current in self.goals:
                goal_found = current
                break
            for nb in self.get_neighbors(current):
                if nb not in visited and nb not in came_from:
                    came_from[nb] = current
                    heapq.heappush(open_heap, (self.heuristic(nb), next(counter), nb))

        path = self._reconstruct(came_from, goal_found)
        return path, explored, self._path_cost(path)

    def astar(self):
        """A*: combines accumulated cost (like UCS) with a heuristic
        estimate (like Greedy) for an optimal and typically faster
        search than UCS alone."""
        counter = itertools.count()
        open_heap = [(self.heuristic(self.start), next(counter), self.start)]
        g_cost = {self.start: 0}
        came_from = {self.start: None}
        visited = set()
        explored = []
        goal_found = None

        while open_heap:
            _, _, current = heapq.heappop(open_heap)
            if current in visited:
                continue
            visited.add(current)
            explored.append(current)
            if current in self.goals:
                goal_found = current
                break
            for nb in self.get_neighbors(current):
                new_g = g_cost[current] + self.edge_cost(nb)
                if nb not in g_cost or new_g < g_cost[nb]:
                    g_cost[nb] = new_g
                    came_from[nb] = current
                    f_cost = new_g + self.heuristic(nb)
                    heapq.heappush(open_heap, (f_cost, next(counter), nb))

        path = self._reconstruct(came_from, goal_found)
        total_cost = g_cost.get(goal_found, 0) if goal_found else 0
        return path, explored, total_cost

    # ------------------------------------------------------------------ #
    # Solve orchestration + animation
    # ------------------------------------------------------------------ #
    def solve(self, name):
        if self.start is None or not self.goals:
            messagebox.showerror("Error", "Please set a start point and at least one goal.")
            return

        self._set_controls_state(tk.DISABLED)
        self.clear_path_visuals()
        self.window.update()

        algo_map = {
            "BFS": self.bfs, "DFS": self.dfs, "UCS": self.ucs,
            "Greedy": self.greedy, "A*": self.astar,
        }

        t0 = time.perf_counter()
        path, explored, cost = algo_map[name]()
        elapsed_ms = (time.perf_counter() - t0) * 1000

        self._animate(path, explored)

        if path:
            self.stats_var.set(
                f"{name}  |  Nodes explored: {len(explored)}  |  "
                f"Path length: {len(path)} cells  |  Path cost: {cost}  |  "
                f"Compute time: {elapsed_ms:.2f} ms"
            )
        else:
            self.stats_var.set(
                f"{name}  |  Nodes explored: {len(explored)}  |  No path found  |  "
                f"Compute time: {elapsed_ms:.2f} ms"
            )
            messagebox.showinfo("No Path", "No path could be found between the start and any goal.")

        self._set_controls_state(tk.NORMAL)

    def _animate(self, path, explored):
        delay = self._get_delay()
        protected = set(self.goals) | {self.start}

        for pos in explored:
            if pos not in protected:
                self.canvas.itemconfig(self.cell_ids[pos[0]][pos[1]], fill=self.COLOR_EXPLORED)
                self.window.update()
                if delay:
                    time.sleep(delay)

        for pos in path:
            if pos not in protected:
                self.canvas.itemconfig(self.cell_ids[pos[0]][pos[1]], fill=self.COLOR_PATH)
                self.window.update()
                if delay:
                    time.sleep(delay * 2)

    def _get_delay(self):
        val = self.speed.get()  # 1 (slow) .. 100 (fast)
        return max(0.0, (101 - val) / 2000.0)

    def _set_controls_state(self, state):
        for btn in self.algo_buttons:
            btn.configure(state=state)

    def run(self):
        self.window.mainloop()


if __name__ == "__main__":
    app = MazeSolver()
    app.run()
