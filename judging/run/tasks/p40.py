import pytest
from rdkit import Chem
from rdkit.Chem import GraphDescriptors


def test_existing():
    for smiles, value in [("CCCCC", 1.40564), ("CCC(C)C", 1.37878), ("CC(C)(C)C", 0.72193)]:
        mol = Chem.MolFromSmiles(smiles)
        ipc = GraphDescriptors.Ipc(mol, avg=1, forceDMat=1)
        assert ipc == pytest.approx(value, abs=1e-3)
        assert GraphDescriptors.AvgIpc(mol, forceDMat=1) == ipc
