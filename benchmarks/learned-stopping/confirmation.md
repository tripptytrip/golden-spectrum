# Fresh layouts after the finish check

The first continuation-only replacement moved some errors to the third question. The narrower check of whether one more reading could finish the case corrected all the five-fit detours on the original layouts. We chose the latter for confirmation, before running the following layouts.

* Fit new networks on 12 new layouts 3100–3111. Use the same training schedule and half sample. Compare a single network and five-fit score average, each with and without the finish check. The primary confirmation result is the five-fit ordered-and-correct fraction on withheld vectors. Include the full distribution separately.
* As a stress test, on the first four new layouts also fit one network on random records containing exactly 4, 5 or 6 of the 7 buttons. Use a new independent ordering per practice object and take nested subsets. No layout or depth hints. This is a single-fit experiment.
* On four more layouts 3200–3203, add a fourth routing button, reusing terminal buttons on disjoint branches to stay at seven. Fit the same five initialisations and check the same metrics. This is a test of what the training procedure can discover on a new mechanism. We refit from scratch. No example supplied to the network ever has a route or an expected stopping time attached.
