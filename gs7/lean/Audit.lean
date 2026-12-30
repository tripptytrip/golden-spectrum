import Golden

-- Kernel dependencies of the results cited in GS7.
#print axioms Golden.recurrence
#print axioms Golden.label_point
#print axioms Golden.prime_forces_start
#print axioms Golden.increasing
#print axioms Golden.admissible
#print axioms Golden.start59
#print axioms Golden.prev59
#print axioms Golden.five_primes_59
#print axioms Golden.infinite_returns
#print axioms Golden.fixed59_infinite_divisors
#print axioms Golden.fixed59_exclusion
#print axioms Golden.fixed59_explicit
#print axioms Golden.rough_many
#print axioms Golden.fixed59_rough_composites
#print axioms Golden.affine_gcd59
#print axioms Golden.no_affine_division59
#print axioms Golden.doubling59
#print axioms Golden.no_strong_quotient59
#print axioms Golden.factor19
#print axioms Golden.finite_sieve_counterexample
#print axioms Golden.factor_constraint
#print axioms Golden.infinitely_many_linear_cutoffs
#print axioms Golden.odd_lucas_iff
#print axioms Golden.weighted_selection
#print axioms Golden.clusters_of_estimates
#print axioms Golden.recurring_pair
#print axioms Golden.two_of_estimates

#check Golden.affine_gcd59
#check Golden.no_affine_division59
#check Golden.doubling59
#check Golden.no_strong_quotient59
#check Golden.fixed59_rough_composites
#check Golden.finite_sieve_counterexample
#check Golden.odd_lucas_iff

-- The outstanding input for GS6 is a hypothesis in both theorem types.
#print Golden.SingleEstimates
#check Golden.clusters_of_estimates
#check Golden.two_of_estimates
