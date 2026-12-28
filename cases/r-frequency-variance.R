# Fix: https://github.com/HenrikBengtsson/matrixStats/commit/b121ae781446037d3d9bc43701c57d96584de1d0
# matrixStats affected: d4bbd78689dd0ad2b30faf559a06c996e6971f7a | repaired: b121ae781446037d3d9bc43701c57d96584de1d0
# Wrong value: 2
# git clone -q --depth 1 --revision=d4bbd78689dd0ad2b30faf559a06c996e6971f7a https://github.com/HenrikBengtsson/matrixStats src-d4bbd7868 && git -C src-d4bbd7868 archive --prefix=matrixStats/ -o matrixStats.tar.gz HEAD && docker run --rm -v "$PWD:/work:ro" -w /work r-base:4.1.3 sh -c 'R CMD INSTALL src-d4bbd7868/matrixStats.tar.gz && Rscript --vanilla r-frequency-variance.R'
# git clone -q --depth 1 --revision=b121ae781446037d3d9bc43701c57d96584de1d0 https://github.com/HenrikBengtsson/matrixStats src-b121ae781 && git -C src-b121ae781 archive --prefix=matrixStats/ -o matrixStats.tar.gz HEAD && docker run --rm -v "$PWD:/work:ro" -w /work r-base:4.1.3 sh -c 'R CMD INSTALL src-b121ae781/matrixStats.tar.gz && Rscript --vanilla r-frequency-variance.R'

library(matrixStats)

# With at least two different values, positive integer counts must give the
# sample variance of the repeated observations.
# For 1, 1, 3, 3 the mean is 2. Four squared distances of 1 give 4/(4 - 1).
observed <- weightedVar(c(1, 3), c(2, 2))
cat(sprintf("Weighted variance = %.17g\n", observed))

# Normalizing weights and centering can change the order of rounding.
stopifnot(isTRUE(abs(observed - 4/3) <= 1e-12 * (4/3)))
values <- c(1, 3, 4)
for (counts in list(c(1, 1, 1), c(2, 1, 3), c(1, 3, 2))) {
    expected <- var(rep(values, counts))
    actual <- weightedVar(values, counts)
    stopifnot(isTRUE(abs(actual - expected) <= 1e-12 * expected))
}
