# Random inputs for cases/r-array-variance.case. See METHOD.md. Arguments: seed, then written or corrected.
# Four finite values as doubles (including whole numbers) in one row, with their mean as the center.
library(matrixStats)
COUNT <- 10000
RTOL <- 1e-14
arguments <- commandArgs(TRUE)
corrected <- arguments[2] == "corrected"
set.seed(as.integer(arguments[1]))
TOP <- .Machine$double.xmax

# n finite doubles with the family name as attribute.
reals <- function(n) {
  family <- sample(c("small integers", "decimals", "ordinary", "offset", "whole range", "boundary"), 1)
  power <- if (runif(1) < 0.5) sample(-1022:1022, 1) else sample(-1022:1022, n, TRUE)
  x <- switch(family,
    "small integers" = as.double(sample(-10:10, n, TRUE)),
    "decimals" = sample(-10000:10000, n, TRUE) / 100,
    "ordinary" = rnorm(n) * 10^runif(1, -3, 3),
    "offset" = sample(c(-1, 1), 1) * 10^runif(1, 0, 15) + rnorm(n),
    "whole range" = sample(c(-1, 1), n, TRUE) * runif(n, 1, 2) * 2^power,
    "boundary" = sample(c(0, 1, -1, 4.94e-324, 2^-1022, TOP, -TOP), n, TRUE))
  list(family = family, x = x)
}

draw <- function() {
  if (runif(1) < 0.2) {
    r <- list(family = "whole doubles", x = sample(c(-1, 1), 4, TRUE) * sample.int(.Machine$integer.max, 4))
  } else r <- reals(4)
  equal <- all(r$x == r$x[1]) && r$x[1] == round(r$x[1]) && abs(r$x[1]) <= 1000
  if (corrected && !equal && !(sd(r$x) > 1e-150 && max(abs(r$x)) < min(1e150, 1000 * sd(r$x)))) return(NULL)
  list(family = r$family, inputs = r$x)
}
pair <- function(x) {
  a <- rowVars(array(x, c(1, 2, 2)), dim. = c(1, 4), center = mean(x))[1]
  b <- rowVars(matrix(x, nrow = 1), center = mean(x))[1]
  stopifnot(length(a) == 1, length(b) == 1)
  c(a, b)
}

drawn <- failed <- list()
failures <- character()
pairs <- undefined <- worst <- 0
for (attempt in seq_len(200 * COUNT)) {
  if (pairs == COUNT) break
  d <- draw()
  if (is.null(d)) next
  answer <- tryCatch(suppressWarnings(pair(d$inputs)), error = function(e) conditionMessage(e))
  if (is.character(answer)) {
    good <- FALSE; gap <- Inf
  } else {
    a <- answer[1]; b <- answer[2]
    if ((is.nan(a) && is.nan(b)) || (is.infinite(a) && identical(a, b))) { undefined <- undefined + 1; next }
    good <- isTRUE(is.finite(a) && is.finite(b) && abs(a - b) <= RTOL * abs(b))
    gap <- if (isTRUE(a == b)) 0 else if (is.finite(a) && is.finite(b)) abs(a - b) / abs(b) else Inf
  }
  pairs <- pairs + 1
  drawn[[d$family]] <- sum(drawn[[d$family]], 1)
  worst <- max(worst, gap)
  if (good) next
  failed[[d$family]] <- sum(failed[[d$family]], 1)
  failures <- c(failures, paste0(paste(format(answer, digits = 17), collapse = " against "), " for ", paste(deparse(d$inputs, control = "digits17"), collapse = "")))
}
cat(sprintf("r-array-variance: seed %s, %d pairs, %d failures, largest relative error %.3g, %d undefined pairs\n", arguments[1], as.integer(pairs), as.integer(sum(unlist(failed))), worst, as.integer(undefined)))
for (family in sort(names(drawn))) cat(sprintf("  %s: %d of %d failed\n", family, as.integer(sum(failed[[family]])), as.integer(drawn[[family]])))
for (line in head(failures, 3)) cat("  failure:", substr(line, 1, 300), "\n")
if (length(failures)) cat("  shortest failure:", failures[which.min(nchar(failures))], "\n")

if (pairs != COUNT) quit(status = 2L)
if (length(failures)) quit(status = 1L)
