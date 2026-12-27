# Report and fix: https://github.com/rdkit/rdkit/pull/9657
# rdkit affected: 2026.9.1 | repaired: 2026.9.2
# Wrong value: 1.400676974335929 bits
# uv run --python 3.12 --with rdkit==2026.9.1 --with numpy==2.2.6 --with pytest pytest rdkit-chain.py
# uv run --python 3.12 --with rdkit==2026.9.2 --with numpy==2.2.6 --with pytest pytest rdkit-chain.py

from math import comb, fsum, log2

import pytest
from rdkit import Chem
from rdkit.Chem.GraphDescriptors import AvgIpc


def path_entropy(n):
    # In det(xI - A) for a path, only fixed points and swaps of neighbours
    # contribute. With k swaps each term has sign (-1)**k and power n - 2*k.
    # Treat each swapped pair as one block. Choose k of the n-k blocks
    # to be pairs. These counts are the absolute polynomial coefficients.
    counts = [comb(n - k, k) for k in range(n // 2 + 1)]
    total = sum(counts)
    return -fsum((c / total) * log2(c / total) for c in counts)


def test_chain_information_matches_path_counts():
    """For a carbon chain, group matchings by size and take the entropy of their counts."""
    # Keep the absolute allowance in RDKit's testIpc, in bits.
    # https://github.com/rdkit/rdkit/blob/Release_2026_09_1/rdkit/Chem/UnitTestGraphDescriptors_2.py#L108-L125
    for n in (120, 119, 60, 5):
        molecule = Chem.MolFromSmiles("C" * n)
        assert AvgIpc(molecule) == pytest.approx(path_entropy(n), abs=0.001, rel=0)
