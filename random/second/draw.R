library(matrixStats)
set.seed(8149)
args <- commandArgs(TRUE)
rule <- args[1]
deadline <- proc.time()[3] + as.numeric(args[2])
draw <- function() {
  if (rule == "r-mixed-addition") {
    a <- matrix(sample(-4000:4000, 1)/4)
    b <- sample(-1000:1000, 1)
    return(c(x_OP_y(a,b,"+",commute=TRUE), x_OP_y(a,b,"+")))
  }
  if (rule == "r-mad-subset") {
    a <- rnorm(sample.int(100, 1))*10^runif(1,-300,300)
    i <- sample.int(length(a), sample.int(100,1), replace=TRUE)
    return(c(weightedMad(a,idxs=i,constant=1),mad(a[i],constant=1)))
  }
  n <- if (rule=="r-array-variance") 4 else sample(2:20,1)
  a <- rnorm(n)
  w <- if (n==4) rep(1,4) else sample.int(floor(10000/n),n,replace=TRUE)
  a <- a/sd(rep(a,w))
  a <- (a+sample(c(-990,0,990),1))*10^runif(1,-149,146)
  if (max(abs(a)) > 1000*sd(rep(a,w))) return(NULL)
  if (rule=="r-array-variance") {
    return(c(rowVars(array(a,c(1,2,2)),dim.=c(1,4),center=mean(a))[1],
             rowVars(matrix(a,nrow=1),center=mean(a))[1]))
  }
  c(weightedVar(a,w),var(rep(a,w)))
}
tol <- switch(rule,"r-array-variance"=1e-14,"r-frequency-variance"=1e-12,0)
count <- errors <- bad <- worst <- 0
while (count < as.numeric(args[3]) || proc.time()[3]<deadline) {
  z <- try(draw(),silent=TRUE)
  if (inherits(z,"try-error") || any(!is.finite(z))) {
    errors <- errors+1
    if (errors==1) print(z)
    if (errors>count+100) stop("no progress")
    next
  }
  if (is.null(z)) next
  gap <- abs(z[1]-z[2])
  count <- count+1
  bad <- bad+(gap>tol*abs(z[2]))
  worst <- max(worst,if(tol>0) gap/abs(z[2]) else gap)
}
cat(rule,count,bad,errors,worst,"\n")
if (bad || errors) quit(status = 1L)
