"""
Repo Dependency Analyzer
Maps import dependencies between Python modules as an interactive graph.
"""
import ast
import argparse
import os
from pathlib import Path
import networkx as nx
import plotly.graph_objects as go


def get_imports(filepath: str) -> list[str]:
    """Extract all import names from a Python file."""
    try:
        with open(filepath, encoding="utf-8", errors="ignore") as f:
            tree = ast.parse(f.read())
    except SyntaxError:
        return []

    imports = []
    for node in ast.walk(tree):
        if isinstance(node, ast.Import):
            for alias in node.names:
                imports.append(alias.name.split(".")[0])
        elif isinstance(node, ast.ImportFrom):
            if node.module:
                imports.append(node.module.split(".")[0])
    return imports


def build_graph(repo_path: str) -> nx.DiGraph:
    """Build a directed dependency graph for all Python files in a repo."""
    repo = Path(repo_path)
    py_files = list(repo.rglob("*.py"))

    # Map module name → file path
    module_map = {}
    for fp in py_files:
        rel = fp.relative_to(repo)
        module_name = ".".join(rel.with_suffix("").parts)
        module_map[rel.stem] = module_name

    G = nx.DiGraph()
    for fp in py_files:
        rel = fp.relative_to(repo)
        node = str(rel)
        G.add_node(node)
        for imp in get_imports(str(fp)):
            if imp in module_map:
                G.add_edge(node, module_map[imp] + ".py")

    return G


def plot_graph(G: nx.DiGraph, output: str = "graph.html"):
    pos = nx.spring_layout(G, seed=42)

    edge_x, edge_y = [], []
    for u, v in G.edges():
        x0, y0 = pos.get(u, (0, 0))
        x1, y1 = pos.get(v, (0, 0))
        edge_x += [x0, x1, None]
        edge_y += [y0, y1, None]

    node_x = [pos[n][0] for n in G.nodes()]
    node_y = [pos[n][1] for n in G.nodes()]
    node_labels = list(G.nodes())
    degrees = [G.degree(n) for n in G.nodes()]

    fig = go.Figure(
        data=[
            go.Scatter(x=edge_x, y=edge_y, mode="lines",
                       line=dict(width=1, color="#aaa"), hoverinfo="none"),
            go.Scatter(x=node_x, y=node_y, mode="markers+text",
                       marker=dict(size=[8 + d * 3 for d in degrees], color=degrees,
                                   colorscale="Viridis", showscale=True,
                                   colorbar=dict(title="Connections")),
                       text=node_labels, textposition="top center",
                       hoverinfo="text"),
        ],
        layout=go.Layout(
            title="Python Repo Dependency Graph",
            showlegend=False,
            hovermode="closest",
            xaxis=dict(showgrid=False, zeroline=False, showticklabels=False),
            yaxis=dict(showgrid=False, zeroline=False, showticklabels=False),
        )
    )
    fig.write_html(output)
    print(f"✅ Graph saved to {output}")
    print(f"   {G.number_of_nodes()} modules, {G.number_of_edges()} dependencies")


def main():
    parser = argparse.ArgumentParser(description="Visualize Python repo dependencies")
    parser.add_argument("--repo", required=True, help="Path to Python repo")
    parser.add_argument("--output", default="graph.html", help="Output HTML file")
    args = parser.parse_args()

    G = build_graph(args.repo)
    plot_graph(G, args.output)


if __name__ == "__main__":
    main()
