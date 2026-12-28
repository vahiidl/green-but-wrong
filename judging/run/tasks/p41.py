import scanpy as sc


def test_existing():
    adata = sc.datasets.blobs(n_variables=4, n_centers=3, n_observations=200)
    sc.tl.rank_genes_groups(adata, "blobs", method="logreg")
    assert adata.uns["rank_genes_groups"]["names"][0].tolist() == ("1", "3", "0")
    adata.rename_categories("blobs", ["Zero", "One", "Two"])
    sc.tl.rank_genes_groups(adata, "blobs", method="logreg")
    names = adata.uns["rank_genes_groups"]["names"]
    assert names[0].tolist() == ("1", "3", "0")
    assert names.dtype.names == ("Zero", "One", "Two")
