# Surface Code Thresholds under Trapped-Ion Noise

A personal project simulating quantum error correction with the rotated surface code, using [Stim](https://github.com/quantumlib/Stim) to generate and sample noisy circuits and [PyMatching](https://github.com/oscarhiggott/PyMatching) to decode them.

![Logical against physical error rate for d = 3, 5, 7 and 9](threshold_plot.png)

## Results

1. **Threshold:** the curves cross at a physical error rate of about 0.7% under uniform circuit-level noise. Below this, increasing the code distance lowers the logical error rate.
2. **Decoder scaling:** at $p = 0.005$, decoding time scales linearly with the number of shots ($s^{0.98}$) and as $d^{3.7}$ with code distance. This is steeper than the number of detectors ($\approx d^3$), likely because errors are dense near the threshold.
3. **Trapped-ion noise (in progress):** how the threshold changes as noise on waiting qubits increases.

## Run it

    pip install -r requirements.txt

Then open `Surface Code Thresholds under Trapped-Ion Noise.ipynb` and run all cells. The threshold sweep takes a couple of minutes.