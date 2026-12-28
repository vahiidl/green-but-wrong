# Fix: https://github.com/HenrikBengtsson/matrixStats/commit/fdab1bc6d2957ddd30388a8818b89471bb316f1f
# matrixStats affected: 1855ccdbcda625bdeaca1e6512fc3738941f67fc | repaired: fdab1bc6d2957ddd30388a8818b89471bb316f1f
# Wrong value: 2.5
# git clone -q --depth 1 --revision=1855ccdbcda625bdeaca1e6512fc3738941f67fc https://github.com/HenrikBengtsson/matrixStats src-1855ccdbc && git -C src-1855ccdbc archive --prefix=matrixStats/ -o matrixStats.tar.gz HEAD && docker run --rm -v "$PWD:/work:ro" -w /work r-base:4.1.3 sh -c 'R CMD INSTALL src-1855ccdbc/matrixStats.tar.gz && Rscript --vanilla r-array-variance.R'
# git clone -q --depth 1 --revision=fdab1bc6d2957ddd30388a8818b89471bb316f1f https://github.com/HenrikBengtsson/matrixStats src-fdab1bc6d && git -C src-fdab1bc6d archive --prefix=matrixStats/ -o matrixStats.tar.gz HEAD && docker run --rm -v "$PWD:/work:ro" -w /work r-base:4.1.3 sh -c 'R CMD INSTALL src-fdab1bc6d/matrixStats.tar.gz && Rscript --vanilla r-array-variance.R'

library(matrixStats)

# Row variance with a supplied mean must agree for array and matrix storage.
array_variance <- function(x) {
    rowVars(array(x, c(1, 2, 2)), dim. = c(1L, 4L), center = mean(x))[1]
}

# Around 2.5 the squared distances sum to 2.25 + 0.25 + 0.25 + 2.25 = 5.
# Dividing by 4 - 1 gives 5/3. Allow relative rounding in the division. Constant rows must give zero.
observed <- array_variance(1:4)
cat(sprintf("Row variance = %.17g\n", observed))
stopifnot(isTRUE(abs(observed - 5/3) <= 1e-14 * (5/3)))

for (x in list(c(1, 1, 2, 4), c(4, 2, 1, 2), rep(2, 4))) {
    expected <- rowVars(matrix(x, nrow = 1), center = mean(x))[1]
    stopifnot(isTRUE(abs(array_variance(x) - expected) <= 1e-14 * abs(expected)))
}
