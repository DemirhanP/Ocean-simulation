# graph.py
from collections import defaultdict
import csv

class FoodWebGraph:
    def __init__(self):
        self.graph = defaultdict(lambda: defaultdict(int))

    def record_event(self, predator, prey):
        self.graph[predator][prey] += 1

    def get_weight(self, predator, prey):
        return self.graph[predator][prey]

    def nodes(self):
        nodes = set(self.graph.keys())
        for prey_dict in self.graph.values():
            nodes.update(prey_dict.keys())
        return nodes

    def edges(self):
        for predator, prey_dict in self.graph.items():
            for prey, weight in prey_dict.items():
                yield predator, prey, weight

    def export_csv(self, filename="food_web.csv"):
        with open(filename, "w", newline="") as f:
            writer = csv.writer(f)
            writer.writerow(["predator", "prey", "weight"])
            for predator, prey, weight in self.edges():
                writer.writerow([predator, prey, weight])
