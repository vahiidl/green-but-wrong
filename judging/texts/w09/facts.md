**Rule:** Relativistic Doppler velocity depends on the ratio of observed to rest frequency. The ratio uses positive frequencies in matching units. With c in km/s, the result is in km/s. The assertion allows 0.013491 km/s around 89.94 km/s.

**Worked answer:** Divide both squared frequencies in the documented formula by the squared rest frequency. The frequency ratio r is 1 − 3e-4 = 0.9997. Then 299792.458 times (1 − r²)/(1 + r²) gives about 89.95122806 km/s, a gap of about 0.01122806 km/s. For comparison, direct squaring of 1e-160 Hz gives 1e-320 Hz². Binary64 spacing there is about 5e-324 Hz².

**Existing tests:** The tests check zero velocity at rest and recovery of shifted gigahertz frequencies after a round trip through velocity. They do not check the input shown in the failing test.
