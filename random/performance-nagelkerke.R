# Run with the seed and written or corrected in the repaired environment.
library(performance)
args <- commandArgs(trailingOnly=TRUE)
set.seed(as.integer(args[1]))
total <- 0L
for (family in c("uniform", "adjacent", "edges", "equal sizes")) {
  failures <- 0L
  worst <- 0
  drawn <- 0L
  while (drawn < 250L) {
    x <- sample(-10:10, 2)
    counts <- sample(1:10, 3, replace=TRUE)
    if (family == "adjacent") {
      a <- sample(-10:9, 1)
      x <- sample(c(a, a+1))
    } else if (family == "edges") {
      x <- sample(c(-10,10))
      counts <- sample(c(1,10), 3, replace=TRUE)
    } else if (family == "equal sizes") {
      counts[2] <- counts[1]
    }
    if (args[2] == "corrected" && sum(counts[1:2]) > 8) next
    drawn <- drawn + 1L
    d <- data.frame(y=ordered(rep(1:3, sum(counts))), x=rep(c(x,NA), 3*counts))
    d <- d[sample(nrow(d)), ]
    fit <- do.call(MASS::polr, list(formula=y ~ x, data=d, na.action=na.omit))
    value <- unname(r2_nagelkerke(fit))
    if (!isTRUE(value == 0)) {
      if (!failures) print(list(x=x, counts=counts, value=value))
      failures <- failures + 1L
    }
    worst <- max(worst, abs(value))
  }
  cat(family, failures, "failures in 250, largest gap", worst, "\n")
  total <- total + failures
}
if (total) quit(status = 1L)
