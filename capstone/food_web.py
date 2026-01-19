# foodweb_viz.py
import csv
import math
import networkx as nx
import matplotlib.pyplot as plt

# ===============================
# Build NetworkX graph from CSV
# ===============================
G = nx.DiGraph()

CSV_FILENAME = "food_web.csv"

with open(CSV_FILENAME, newline="") as f:
    reader = csv.DictReader(f)
    for row in reader:
        predator = row["predator"]
        prey = row["prey"]
        weight = int(row["weight"])

        # Arrow direction: prey → predator
        G.add_edge(
            prey,
            predator,
            weight=weight,                        # REAL count
            layout_weight=math.log10(weight + 1)  # ONLY for layout
        )

# ===============================
# Layout
# ===============================
NODE_SIZE = 1200
NODE_RADIUS = math.sqrt(NODE_SIZE) / 2  # points (matplotlib units)

pos = nx.spring_layout(
    G,
    seed=42,
    weight="layout_weight",  # 🔑 stable geometry
    k=1.2
)

# ===============================
# Resolve node collisions
# ===============================
def resolve_collisions(pos, radius, iterations=50):
    nodes = list(pos.keys())

    for _ in range(iterations):
        for i in range(len(nodes)):
            for j in range(i + 1, len(nodes)):
                n1, n2 = nodes[i], nodes[j]
                x1, y1 = pos[n1]
                x2, y2 = pos[n2]

                dx = x2 - x1
                dy = y2 - y1
                dist = math.hypot(dx, dy)
                min_dist = radius * 2

                if dist == 0:
                    dx, dy = 0.01, 0.01
                    dist = math.hypot(dx, dy)

                if dist < min_dist:
                    overlap = (min_dist - dist) / 2
                    ux = dx / dist
                    uy = dy / dist

                    pos[n1] = (x1 - ux * overlap, y1 - uy * overlap)
                    pos[n2] = (x2 + ux * overlap, y2 + uy * overlap)

    return pos

# collision radius scaled to layout coordinate space
pos = resolve_collisions(pos, NODE_RADIUS / 100)

# ===============================
# Draw graph
# ===============================
plt.figure(figsize=(10, 10))

nx.draw_networkx_nodes(
    G,
    pos,
    node_size=NODE_SIZE,
    node_color="white",
    edgecolors="black",
    linewidths=1.5
)

edges = list(G.edges(data=True))

nx.draw_networkx_edges(
    G,
    pos,
    edgelist=edges,
    width=1.8,
    arrows=True,
    arrowstyle="-|>",
    arrowsize=18,
    min_source_margin=NODE_RADIUS,
    min_target_margin=NODE_RADIUS
)

nx.draw_networkx_labels(
    G,
    pos,
    font_size=12,
    font_weight="bold"
)

# 🔑 SHOW REAL COUNTS FROM CSV
edge_labels = {
    (u, v): f"{d['weight']:,}" for u, v, d in edges
}

nx.draw_networkx_edge_labels(
    G,
    pos,
    edge_labels=edge_labels,
    font_size=10
)

plt.title(
    "Food Web Graph\n(Layout = log-scaled, Labels = real counts from CSV)",
    fontsize=14
)
plt.axis("off")
plt.tight_layout()
plt.show()
