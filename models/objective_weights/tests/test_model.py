"""Fast sanity checks: python -m pytest -q  (no terrain run needed)."""
import numpy as np

from skimodel.config import DEFAULT as cfg
from skimodel.consensus import regret_matrix
from skimodel.objective import mix_score, mix_violation, variety_score


def test_mix_score_is_one_at_target():
    frac, s = mix_score(np.array([20.0, 40.0, 40.0]), cfg)
    assert np.allclose(frac, [0.2, 0.4, 0.4]) and np.isclose(s, 1.0)
    assert mix_violation(frac, cfg) == 0


def test_mix_violation_outside_tolerance():
    frac, _ = mix_score(np.array([50.0, 30.0, 20.0]), cfg)  # 30 pts too much green
    assert mix_violation(frac, cfg) > 0


def test_variety_bounds():
    assert np.isclose(variety_score(np.array([5, 0, 0, 0, 0])), 0.0)
    assert np.isclose(variety_score(np.array([1, 1, 1, 1, 1])), 1.0)


def test_objective_linear_in_weights():
    """E_w[J(D;w)] == J(D; E[w]) -- the fact the aggregation step relies on."""
    rng = np.random.default_rng(0)
    s = rng.random(7)
    W = rng.dirichlet(np.ones(7), size=500)
    assert np.isclose((W @ s).mean(), W.mean(0) @ s)


def test_regret_zero_for_best_design():
    S = np.array([[1.0, 0.0], [0.0, 1.0], [0.5, 0.5]])
    W = np.array([[1.0, 0.0], [0.0, 1.0]])
    R = regret_matrix(S, W)
    assert R[0, 0] == 0 and R[1, 1] == 0 and np.allclose(R[:, 2], 0.5)
