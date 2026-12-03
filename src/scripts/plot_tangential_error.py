"""Draw the tangent-plane view used in the sphere extraction section."""
from pathlib import Path
import argparse

import matplotlib.pyplot as plt
import numpy as np


def draw(path):
    fig, ax = plt.subplots(figsize=(5.5, 2.8), layout="constrained")
    angle = np.linspace(0, 2*np.pi, 300)
    ax.plot(np.cos(angle), np.sin(angle), ":", color="0.55", lw=1)
    for x, y in [(1, 0), (0, 1)]:
        ax.annotate("", (x, y), (0, 0),
                    arrowprops=dict(arrowstyle="-|>", color="black", lw=1.8))
    ax.plot([.13, .13, 0], [0, .13, .13], color="black", lw=.8)
    ax.plot(0, 0, "ko", ms=3)
    ax.text(1.08, 0, r"$\delta\mathbf{E}_t$", va="center", fontsize=13)
    ax.text(.12, 1.05, r"$\mathbf{n}\times\delta\mathbf{E}$", fontsize=13)
    ax.text(.12, -.26, r"$\mathbf{y}$", fontsize=12)
    ax.text(-1.05, -1.18, r"$\odot\ \mathbf{n}$ out of page", fontsize=11)
    ax.set(xlim=(-1.6, 1.8), ylim=(-1.3, 1.3), aspect="equal")
    ax.axis("off")
    fig.savefig(path, bbox_inches="tight")
    plt.close(fig)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("path", type=Path)
    draw(parser.parse_args().path)
