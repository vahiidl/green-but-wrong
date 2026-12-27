"""Check both dimensions after repeated even splits across two workers."""
import random
import sys

import MDAnalysis as mda
import numpy as np
from MDAnalysis.analysis.gnm import GNMAnalysis


def matches(frames, atoms):
    points = mda.Universe.empty(atoms, n_frames=frames, trajectory=True)
    for step in points.trajectory:
        step.positions[:, 0] = np.arange(atoms) + step.frame
    result = GNMAnalysis(points, select="all", cutoff=1.5).run(
        backend="multiprocessing", n_workers=2
    )
    return result.results.eigenvectors.shape == (frames, atoms)


if __name__ == "__main__":
    rng = random.Random(int(sys.argv[1]))
    pairs = [(f, a) for f in (4, 6, 8) for a in (3, 4, 5)]
    for label, inputs in [("all", pairs), ("uniform", rng.choices(pairs, k=1000))]:
        failed = sum(not matches(f, a) for f, a in inputs)
        print(label, len(inputs), failed, flush=True)
        if failed:
            sys.exit(1)
