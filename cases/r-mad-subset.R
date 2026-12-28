# Fix: https://github.com/HenrikBengtsson/matrixStats/commit/b72d43881db55ef9b47ee40e223f445169ed577d
# matrixStats affected: 9e3c8acdd055454d7bbae337bfc462ad0b3a3e7f | repaired: b72d43881db55ef9b47ee40e223f445169ed577d
# Wrong value: 3
# git clone -q --depth 1 --revision=9e3c8acdd055454d7bbae337bfc462ad0b3a3e7f https://github.com/HenrikBengtsson/matrixStats src-9e3c8acdd && git -C src-9e3c8acdd archive --prefix=matrixStats/ -o matrixStats.tar.gz HEAD && docker run --rm -v "$PWD:/work:ro" -w /work r-base:4.1.3 sh -c 'R CMD INSTALL src-9e3c8acdd/matrixStats.tar.gz && Rscript --vanilla r-mad-subset.R'
# git clone -q --depth 1 --revision=b72d43881db55ef9b47ee40e223f445169ed577d https://github.com/HenrikBengtsson/matrixStats src-b72d43881 && git -C src-b72d43881 archive --prefix=matrixStats/ -o matrixStats.tar.gz HEAD && docker run --rm -v "$PWD:/work:ro" -w /work r-base:4.1.3 sh -c 'R CMD INSTALL src-b72d43881/matrixStats.tar.gz && Rscript --vanilla r-mad-subset.R'

library(matrixStats)

# Selecting indices must give the same unscaled MAD as subsetting first.
x <- c(1, 2, 4, 100, 1000)
# The first three have median 2. Their distances 1, 0, 2 have median 1.
observed <- weightedMad(x, idxs = 1:3, constant = 1)
cat("Median absolute deviation =", observed, "\n")
stopifnot(isTRUE(observed == 1))

# These unscaled distances are exact multiples of one half.
for (indices in list(1:2, 2:3, c(1, 3))) {
    actual <- weightedMad(x, idxs = indices, constant = 1)
    stopifnot(isTRUE(actual == mad(x[indices], constant = 1)))
}
