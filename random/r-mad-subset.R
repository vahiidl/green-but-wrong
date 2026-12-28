# Random inputs for cases/r-mad-subset.case. See METHOD.md. Arguments: seed, then written or corrected.
# One to 200 values and any nonempty selection by position, in any order, with repeats or by exclusion.
library(matrixStats)
COUNT <- 10000
RTOL <- 0
arguments <- commandArgs(TRUE)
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

# Short in half of the draws, up to the high limit in the others.
size <- function(low, high) sample(low:(if (runif(1) < 0.5) low + 4 else high), 1)

draw <- function() {
  n <- size(1, 200)
  r <- reals(n)
  idx <- switch(sample(4, 1), sample.int(n, sample.int(n, 1)), sample.int(n, size(1, 50), TRUE), sort(sample.int(n, sample.int(n, 1))), -sample.int(n, sample.int(n, 1)))
  chosen <- length(r$x[idx])
  if (chosen == 0) return(NULL)
  list(family = paste(r$family, if (chosen %% 2) "odd count" else "even count", sep = ", "), inputs = list(x = r$x, idx = idx))
}
pair <- function(d) c(weightedMad(d$x, idxs = d$idx, constant = 1), mad(d$x[d$idx], constant = 1))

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
cat(sprintf("r-mad-subset: seed %s, %d pairs, %d failures, largest relative error %.3g, %d undefined pairs\n", arguments[1], as.integer(pairs), as.integer(sum(unlist(failed))), worst, as.integer(undefined)))
for (family in sort(names(drawn))) cat(sprintf("  %s: %d of %d failed\n", family, as.integer(sum(failed[[family]])), as.integer(drawn[[family]])))
for (line in head(failures, 3)) cat("  failure:", substr(line, 1, 300), "\n")
if (length(failures)) cat("  shortest failure:", failures[which.min(nchar(failures))], "\n")

if (pairs != COUNT) quit(status = 2L)
if (length(failures)) quit(status = 1L)
