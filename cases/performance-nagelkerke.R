# Fix: https://github.com/easystats/performance/pull/804
# performance affected: 0.13.0 | repaired: 0.14.0
# Wrong value: 0.9 instead of 0
# docker run --rm -v "$PWD:/work:ro" -w /work r-base:4.4.3 Rscript --vanilla performance-nagelkerke.R 0.13.0
# docker run --rm -v "$PWD:/work:ro" -w /work r-base:4.4.3 Rscript --vanilla performance-nagelkerke.R 0.14.0

versions <- c(insight="1.2.0", datawizard="1.0.2", bayestestR="0.15.3",
              performance=commandArgs(trailingOnly=TRUE)[1])
.libPaths(c(tempdir(), .libPaths()))
for (pkg in names(versions)) {
  url <- sprintf("https://codeload.github.com/cran/%s/tar.gz/%s", pkg, versions[[pkg]])
  file <- file.path(tempdir(), paste0(pkg, ".tar.gz"))
  download.file(url, file, quiet=TRUE)
  install.packages(file, repos=NULL, type="source", lib=tempdir(), quiet=TRUE)
  stopifnot(as.character(packageVersion(pkg)) == versions[[pkg]])
}
# One triple at each x gives both models log likelihood -6 ln(3).
# Identical likelihoods give (1 - exp(0)) / (1 - 1/9) = 0.
for (missing in c(2, 1, 4)) {
  d <- data.frame(y=ordered(rep(1:3, 2+missing)), x=rep(c(-1,1,rep(NA,missing)), each=3))
  fit <- MASS::polr(y ~ x, data=d, na.action=na.omit)
  value <- performance::r2_nagelkerke(fit)
  if (value != 0) stop("Expected 0, got ", value)
}
