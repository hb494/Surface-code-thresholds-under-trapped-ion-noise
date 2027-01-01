import stim
import numpy as np
from pymatching import Matching

def create_ion_circuit(
        distance: int,
        physical_err_rate: float,
        t_ms: float,
        ) -> stim.Circuit:
    """Build a new circuit with realistic trapped-ion noise.

    Single qubit gates have a tenth of the physical error rate. Waiting data qubits 
    have only Z error with a probability set by the time per round.

    Parameters
    ----------
    distance: int
        The surface code distance.
    physical_err_rate: float
        Error probability of two-qubit gates, measurement and reset.
    t_ms: float
        Time per round in milliseconds.

    Returns
    -------
    stim.Circuit
        A new surface code circuit with physical error rates inspired by trapped-ion
        noise.
    """
    
    single_qubit_gate = 0.1 * physical_err_rate
    waiting_error_p = 0.222
    T_2 = 2200 # ms

    circuit_initial = stim.Circuit.generated("surface_code:rotated_memory_x",
										distance=distance,
										rounds=distance, # Distance = Round
										after_clifford_depolarization=physical_err_rate, # Two-qubit gate error
										before_measure_flip_probability=physical_err_rate, # Measurement error
										before_round_data_depolarization=waiting_error_p, # Waiting error (initial is arbitrary)
										after_reset_flip_probability=physical_err_rate # Reset error
										)

    # We need the single-qubit gate error to be 0.1p (this is inside after clifford)
    # We also need Z errors only in waiting error. Before round gives random X, Y and Z

    p_z_wait = (1 - np.exp(-(t_ms / T_2))) / 2

    new_circuit = stim.Circuit()
    for inst in circuit_initial.flattened():

        if inst.name == "DEPOLARIZE1":
            qubits = inst.targets_copy()
            probability = inst.gate_args_copy()[0]

            if probability == waiting_error_p:
                new_circuit.append("Z_ERROR", qubits, p_z_wait)
            else:
                new_circuit.append("DEPOLARIZE1", qubits, single_qubit_gate)
        else:
            new_circuit.append(inst)

    return new_circuit

def logical_error_rate(circuit: stim.Circuit, n_shots: int) -> float:
    """The proportion of logical errors out of total shots for a given circuit.

    Parameters
    ----------
    circuit: stim.Circuit
        The surface code used.
    n_shots: int
        The number of times the circuit is run.
    
    Returns
    -------
    float
        Fraction of shots where the decoder's prediction was wrong.
    """

    model = circuit.detector_error_model(decompose_errors=True)
    matching = Matching.from_detector_error_model(model)
    
    sampler = circuit.compile_detector_sampler()
    syndrome, actual_observables = sampler.sample(shots=n_shots, separate_observables=True)

    predicted_observables = matching.decode_batch(syndrome)
    
    num_errors = np.sum(np.any(predicted_observables != actual_observables, axis=1))

    return num_errors / n_shots

def find_crossing(all_curves: list[list[np.float64]], physical_errs: list[float]) -> list[np.float64]:
    """Find the point where the curves for the two largest distances cross.

    Parameters
    ----------
    all_curves: list[list[np.float64]]
        The data points for the p_L vs p curves, for each time and distance.
    physical_errs: list[float]
        The physical error rates at which each p_L was found, in increasing order.

    Returns
    -------
    list[np.float64]
        The threshold for each time value.
    """
    
    thresholds = []
 
    for curves in all_curves:
        diff = np.log(curves[-1]) - np.log(curves[-2]) # Plotted on a log scale

        for i in range(len(diff) - 1):
            if diff[i] < 0 and diff[i + 1] >= 0:
                p_i = physical_errs[i]
                p_j = physical_errs[i + 1]

                m = (diff[i + 1] - diff[i]) / (p_j - p_i)
                threshold = p_i - (diff[i] / m)
                thresholds.append(threshold)
                break

    return thresholds
