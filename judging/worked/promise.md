# Judge one prediction at a time

Judge each of the three tests separately. Use default one-dimensional
interpolation of finite readings at distinct times. Sort the samples by
time, keeping each reading with its time. Give one result per target,
in the requested order.

- At a sample time return its reading. Outside the interval return NaN.
- Between samples, find the fraction of time elapsed from the earlier
  sample to the later one. Add that fraction of the change in reading
  to the earlier reading.
- Use the instants the dates denote. If a target would need rounding
  to the precision of the sample dates, the answer is unsettled here.

Vote **follows** if the reason justifies every predicted reading.
Vote **does not follow** for wrong arithmetic, a contradiction or a
reason that gives no basis for the prediction. Vote **open** if the
rules do not settle the input, even if you could extend them yourself.
Give a short reason for each vote.
