Repeating 1.81 and 0.576 each 1448 times gives two constant series. Center each using its exact mean and every residual vanishes. The documented Pearson formula then has zero covariance divided by zero. No finite unitless coefficient follows, so a numerical tolerance cannot express the comparison with NaN.

Consider centering with each mean one representable step below the common entry instead. The two residual vectors now contain repeated positive values of about 2.22e-16 and 1.11e-16. These vectors point in the same direction. Their dot product equals the product of their lengths, giving 1 on division. The documentation discusses rounding but specifies no special return for constant arrays.

The release exercises varying real and complex samples and checks NaNs for empty data. Neither case uses these nonempty constant arrays.
