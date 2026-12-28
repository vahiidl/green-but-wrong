# Report: https://github.com/MDAnalysis/mdanalysis/issues/5494
# Fix: https://github.com/MDAnalysis/mdanalysis/pull/5495
# MDAnalysis affected: 2.10.0 | repaired: 2.11.0
# Wrong value: 2 rows and 6 columns instead of 4 rows and 3 columns
# uv run --python 3.12 --with MDAnalysis==2.10.0 --with numpy==2.2.6 --with pytest pytest mdanalysis-frames.py
# uv run --python 3.12 --with MDAnalysis==2.11.0 --with numpy==2.2.6 --with pytest pytest mdanalysis-frames.py

import MDAnalysis as mda
import numpy as np
from MDAnalysis.analysis.gnm import GNMAnalysis


def test_parallel_vectors_keep_one_row_per_frame():
    """Each frame gives one vector with one entry per selected atom."""
    for frames, atoms in [(4, 3), (6, 4), (8, 5)]:
        universe = mda.Universe.empty(atoms, n_frames=frames, trajectory=True)
        for step in universe.trajectory:
            step.positions[:, 0] = np.arange(atoms) + step.frame

        # Points one unit apart, with only immediate neighbours connected.
        serial = GNMAnalysis(universe, select="all", cutoff=1.5).run()
        assert serial.results.eigenvectors.shape == (frames, atoms)

        parallel = GNMAnalysis(universe, select="all", cutoff=1.5).run(
            backend="multiprocessing", n_workers=2
        )
        # In the first example, two blocks of 2 rows by 3 columns stack to 4 by 3.
        # The total of 12 entries alone would also accept 2 by 6.
        assert parallel.results.eigenvectors.shape == (frames, atoms)
