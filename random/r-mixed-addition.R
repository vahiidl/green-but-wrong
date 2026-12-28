# Random inputs for cases/r-mixed-addition.case. See METHOD.md. Arguments: seed, then written or corrected.
# One cell with a finite multiple of one quarter and one integer. Small is read as the whole integer type.
library(matrixStats)
COUNT <- 10000
RTOL <- 0
arguments <- commandArgs(TRUE)
set.seed(as.integer(arguments[1]))
TOP <- .Machine$double.xmax

draw <- function() {
  family <- sample(c("near zero", "up to 2^51", "above 2^51"), 1)
  value <- switch(family,
    "near zero" = sample(-400:400, 1) / 4,
    "up to 2^51" = sample(c(-1, 1), 1) * floor(2^runif(1, 0, 53)) / 4,
    "above 2^51" = sample(c(-1, 1), 1) * runif(1, 1, 2) * 2^sample(52:1023, 1))
  offset <- if (runif(1) < 0.5) sample(-10:10, 1) else sample(c(-1L, 1L), 1) * sample.int(.Machine$integer.max, 1)
  list(family = family, inputs = list(value = value, offset = offset))
}
pair <- function(d) c(x_OP_y(matrix(d$value), d$offset, "+", commute = TRUE)[1], x_OP_y(matrix(d$value), d$offset, "+")[1])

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
cat(sprintf("r-mixed-addition: seed %s, %d pairs, %d failures, largest relative error %.3g, %d undefined pairs\n", arguments[1], as.integer(pairs), as.integer(sum(unlist(failed))), worst, as.integer(undefined)))
for (family in sort(names(drawn))) cat(sprintf("  %s: %d of %d failed\n", family, as.integer(sum(failed[[family]])), as.integer(drawn[[family]])))
for (line in head(failures, 3)) cat("  failure:", substr(line, 1, 300), "\n")
if (length(failures)) cat("  shortest failure:", failures[which.min(nchar(failures))], "\n")

if (pairs != COUNT) quit(status = 2L)
if (length(failures)) quit(status = 1L)
