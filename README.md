# 🧩 AI Maze Solver & Pathfinding Visualizer

An interactive **AI Maze Solver** built in **Python** using **Tkinter** that demonstrates and compares classical pathfinding algorithms through real-time visualization.

The application allows users to create custom mazes, add weighted terrain, generate random obstacles, and observe how different search algorithms explore the environment to find a path from the start node to one or multiple goal nodes.

---

## 🚀 Features

- 🎯 Interactive maze editor
- 🟢 Custom start node
- 🔵 Multiple goal nodes
- ⬛ Dynamic obstacle placement
- ⚖️ Weighted terrain (movement cost 1–9)
- 📏 Adjustable grid size
- 🎲 Random obstacle generation with configurable density
- ⚡ Adjustable animation speed
- 📊 Real-time algorithm statistics
- 🎨 Step-by-step visualization of explored nodes
- 🛣️ Final path highlighting

---

# 📖 Implemented Algorithms

## Breadth-First Search (BFS)

Breadth-First Search explores the maze level by level.

### Characteristics

- Complete
- Optimal for unweighted graphs
- Does not consider terrain weights

Time Complexity

```
O(V + E)
```

Space Complexity

```
O(V)
```

---

## Depth-First Search (DFS)

Depth-First Search explores as deeply as possible before backtracking.

### Characteristics

- Complete (finite graph)
- Not optimal
- Fast in some situations
- Low implementation complexity

Time Complexity

```
O(V + E)
```

Space Complexity

```
O(V)
```

---

## Uniform Cost Search (UCS)

Uniform Cost Search expands the node with the lowest accumulated path cost.

### Characteristics

- Complete
- Optimal
- Supports weighted terrain

Time Complexity

```
O((V + E) log V)
```

Space Complexity

```
O(V)
```

---

## Greedy Best-First Search

Greedy Search selects the node with the smallest heuristic value.

### Characteristics

- Uses heuristic only
- Usually fast
- Not guaranteed to find the optimal path

Time Complexity

Worst Case

```
O(E log V)
```

---

## A* Search

A* combines the accumulated path cost with a heuristic estimate.

```
f(n) = g(n) + h(n)
```

where

- g(n) = actual path cost
- h(n) = heuristic estimate (Manhattan Distance)

### Characteristics

- Complete
- Optimal (with an admissible heuristic)
- Efficient for many real-world applications

Time Complexity

Worst Case

```
O(E log V)
```

---

# 🧠 AI Concepts Demonstrated

- State Space Search
- Graph Traversal
- Graph Search Algorithms
- Heuristic Search
- Cost-Based Optimization
- Priority Queues
- Path Reconstruction
- Manhattan Distance Heuristic
- Search Visualization
- Algorithm Performance Analysis

---

# 🎮 User Controls

| Tool | Description |
|-------|-------------|
| Start | Set the starting node |
| Goal | Add one or multiple goal nodes |
| Obstacle | Draw walls |
| Weighted Terrain | Assign movement costs from 1–9 |
| Eraser | Remove objects |
| Random Obstacles | Automatically generate obstacles |
| Reset Grid | Clear the entire maze |
| Clear Path | Remove only visualization results |

---

# 📊 Performance Metrics

After running an algorithm, the application displays:

- Number of explored nodes
- Path length
- Total path cost
- Execution time

This makes it easy to compare algorithm efficiency under different maze configurations.

---

# 🛠 Technologies

- Python 3
- Tkinter
- Heap Queue (heapq)
- Collections (deque)
- Object-Oriented Programming (OOP)

---

# 📂 Project Structure

```
MazeSolver
│
├── Maze Editor
├── Grid Renderer
├── Visualization Engine
├── Search Algorithms
│   ├── BFS
│   ├── DFS
│   ├── UCS
│   ├── Greedy
│   └── A*
├── Animation System
└── Statistics Panel
```

---

# ▶️ Installation

Clone the repository

```bash
git clone https://github.com/M0hammad-emad/AI-Maze-Solver-with-Pathfinding-Algorithms.git
```

Navigate to the project

```bash
cd AI-Maze-Solver-with-Pathfinding-Algorithms
```

Run the application

```bash
python maze_solver.py
```

---

# 🎯 Applications

The algorithms demonstrated in this project are widely used in:

- Artificial Intelligence
- Robotics
- Autonomous Navigation
- Video Games
- GPS Navigation Systems
- Warehouse Robots
- Path Planning
- Search Problems
- Computer Graphics

---

# 📸 Screenshots

> Add screenshots or GIFs here to demonstrate the visualization.

Example:

```
images/
    maze.png
    bfs.gif
    astar.gif
```

---

# 🔮 Future Improvements

- Diagonal movement
- Bidirectional Search
- Dijkstra Visualization
- Jump Point Search
- Maze generation algorithms
- Save/Load mazes
- Dark mode
- Performance comparison charts

---

# 👨‍💻 Author

**Mohammad Emad**

GitHub:
https://github.com/M0hammad-emad

If you found this project useful, consider giving it a ⭐ on GitHub!
