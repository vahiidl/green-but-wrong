# Fix: https://github.com/HenrikBengtsson/matrixStats/commit/9f09f2977008ebe4f53fe66fc6b95acf9a709c1d
# matrixStats affected: e93156780b17468b6aa63b91cd61f7869984c830 | repaired: 9f09f2977008ebe4f53fe66fc6b95acf9a709c1d
# Wrong value: 2
# git clone -q --depth 1 --revision=e93156780b17468b6aa63b91cd61f7869984c830 https://github.com/HenrikBengtsson/matrixStats src-e93156780 && git -C src-e93156780 archive --prefix=matrixStats/ -o matrixStats.tar.gz HEAD && docker run --rm -v "$PWD:/work:ro" -w /work r-base:4.1.3 sh -c 'R CMD INSTALL src-e93156780/matrixStats.tar.gz && Rscript --vanilla r-mixed-addition.R'
# git clone -q --depth 1 --revision=9f09f2977008ebe4f53fe66fc6b95acf9a709c1d https://github.com/HenrikBengtsson/matrixStats src-9f09f2977 && git -C src-9f09f2977 archive --prefix=matrixStats/ -o matrixStats.tar.gz HEAD && docker run --rm -v "$PWD:/work:ro" -w /work r-base:4.1.3 sh -c 'R CMD INSTALL src-9f09f2977/matrixStats.tar.gz && Rscript --vanilla r-mixed-addition.R'

library(matrixStats)

# Reversing the operands must preserve the sum of a matrix and an integer.
# One plus three halves gives five halves, or 2.5.
observed <- x_OP_y(matrix(1.5), 1L, "+", commute = TRUE)
cat("Reversed sum =", observed, "\n")
stopifnot(isTRUE(observed == 2.5))

# Quarter steps plus small integers are exact in binary.
for (value in c(-2.75, -0.5, 2.25)) {
    x <- matrix(value)
    for (offset in c(-2L, 5L)) {
        reversed <- x_OP_y(x, offset, "+", commute = TRUE)
        stopifnot(isTRUE(reversed == x_OP_y(x, offset, "+")))
    }
}
