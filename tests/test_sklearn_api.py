"""The scikit-learn conventions of :class:`cocross.CoCross`.

``CoCross`` takes a :class:`cocross.Schema` instead of an array, so the generic
``check_estimator`` suite does not apply; these tests check the parts of the contract that
do: parameters, cloning, ``fit`` returning ``self``, fitted attributes and the text form.
"""

from __future__ import annotations

import numpy as np
import pytest
from sklearn.base import BaseEstimator, clone

from cocross import CoCross, Schema

PARAMS = {
    "method": "median",
    "init": "random",
    "n_init": 2,
    "max_iter": 7,
    "patience": 2,
    "damping": 0.25,
    "relation_weighting": "inverse_size",
    "objective": "weighted",
    "refine": None,
    "random_state": 3,
}


def chain_schema(seed: int = 0) -> Schema:
    """parts - tools - machines with three planted blocks and shuffled rows and columns."""
    rng = np.random.default_rng(seed)
    uses = np.kron(np.eye(3), np.ones((4, 3)))
    fits = np.kron(np.eye(3), np.ones((3, 2)))
    p, t, m = rng.permutation(12), rng.permutation(9), rng.permutation(6)
    s = Schema()
    s.add_relation("part", "tool", uses[p][:, t], name="uses")
    s.add_relation("tool", "machine", fits[t][:, m], name="fits")
    return s


@pytest.fixture(scope="module")
def fitted() -> tuple[CoCross, Schema]:
    s = chain_schema()
    return CoCross(n_init=2, random_state=0).fit(s), s


def test_is_a_scikit_learn_estimator():
    assert isinstance(CoCross(), BaseEstimator)


def test_get_params_lists_every_constructor_argument():
    params = CoCross().get_params()
    for key in PARAMS:
        assert key in params
    assert params["method"] == "barycenter"
    assert params["init"] == "spectral"


def test_set_params_round_trip():
    model = CoCross()
    assert model.set_params(**PARAMS) is model
    params = model.get_params()
    for key, value in PARAMS.items():
        assert params[key] == value


def test_set_params_rejects_unknown_names():
    with pytest.raises(ValueError):
        CoCross().set_params(no_such_parameter=1)


def test_clone_keeps_parameters_and_drops_fitted_state(fitted):
    model, _ = fitted
    model.set_params(n_init=2)
    copy = clone(model)
    assert copy is not model
    assert copy.get_params() == model.get_params()
    assert not hasattr(copy, "orders_")


def test_clone_of_constructed_estimator_equals_parameters():
    model = CoCross(**PARAMS)
    assert clone(model).get_params() == model.get_params()


def test_fit_returns_self():
    model = CoCross(n_init=1, random_state=0)
    assert model.fit(chain_schema()) is model


def test_fit_rejects_arrays():
    with pytest.raises(TypeError):
        CoCross(n_init=1).fit(np.eye(3))


def test_fitted_attributes(fitted):
    model, s = fitted
    for name in ("orders_", "positions_", "crossings_", "crossing_ratios_", "objective_", "history_",
                 "n_iter_", "schema_"):
        assert hasattr(model, name), name
    assert model.schema_ is s
    assert set(model.orders_) == set(s.sets)
    for set_name, entity_set in s.sets.items():
        order = np.asarray(model.orders_[set_name])
        assert sorted(order.tolist()) == list(range(entity_set.n))
        pos = np.asarray(model.positions_[set_name])
        assert np.array_equal(pos[order], np.arange(entity_set.n))
    names = {r.name for r in s.relations}
    assert set(model.crossings_) == names
    assert set(model.crossing_ratios_) == names
    assert np.isfinite(model.objective_)
    assert isinstance(model.n_iter_, int) and model.n_iter_ >= 0
    assert len(model.history_) >= 1


def test_fit_recovers_planted_blocks(fitted):
    model, _ = fitted
    block = model.reordered("uses")
    # every row of the reordered table has its ones in one contiguous run
    for row in np.asarray(block):
        ones = np.flatnonzero(row)
        assert ones.size == 3 and ones[-1] - ones[0] == 2


def test_fit_is_reproducible_with_random_state():
    a = CoCross(n_init=3, random_state=5).fit(chain_schema(1))
    b = CoCross(n_init=3, random_state=5).fit(chain_schema(1))
    for name in a.orders_:
        assert np.array_equal(a.orders_[name], b.orders_[name])
    assert a.objective_ == b.objective_


def test_refit_of_a_clone_gives_the_same_result(fitted):
    model, s = fitted
    again = clone(model).fit(s)
    assert again.objective_ == pytest.approx(model.objective_)


def test_repr_shows_changed_parameters():
    text = repr(CoCross(method="median", n_init=3))
    assert text.startswith("CoCross(")
    assert "median" in text and "n_init=3" in text
    assert repr(CoCross()) == "CoCross()"


def test_summary_and_labels(fitted):
    model, s = fitted
    text = model.summary()
    assert "uses" in text and "fits" in text
    labels = model.labels("tool")
    assert sorted(labels) == sorted(s.sets["tool"].labels)
