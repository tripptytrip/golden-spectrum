# Revision after the training runs

Before running the three-body evaluation, the proposed bounded-output network got stuck on three-against-one truth tables for 14 of 20 seeds, including the specified first seed. Six reached a two-against-two interaction. Retain seed 1601 as the original result. Do not select a successful start on the physical tests.

Try the same prediction task with a real-valued final layer. Maximise the fraction of output mean square left over after least squares, giving the denominator a small positive floor. This avoids pushing the output through a saturating nonlinearity. Threshold only at deployment. Use the same hidden layer and optimiser, both the original seeds and 20 fresh seeds 2601 through 2620. Use 2601 for all revised deployment tests regardless of the other results. Keep the failed fits.

This revision uses no physical samples. It changes the training objective after inspecting the first fits. If two learned networks have exactly the same binary response table, cache calculations of their discrete predictions. A complemented answer represents the same partition.
