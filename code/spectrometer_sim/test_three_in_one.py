"""Checks of three_in_one.py against things that are known without it.

Run:  uv run pytest code/spectrometer_sim
"""
import numpy as np
import pytest

import three_in_one as sim

PERFECT = dict(slit_width=1e-3, slit_height=0.01, blur=0.0, distortion=0.0)


@pytest.mark.parametrize("number, wavelength", [(1, 435.8), (1, 546.1), (1, 656.3), (2, 435.8), (2, 546.1), (2, 640.2)])
def test_rays_go_where_the_grating_equation_says(number, wavelength):
    d = sim.setup(number, **PERFECT)
    x, _ = sim.photograph(wavelength, d)
    angle = np.degrees(np.arctan(np.median(x) * d["pixel"] / d["focal"])) + d["detector_angle"]
    assert angle == pytest.approx(sim.beam_angle(wavelength, d["order"]), abs=0.05)


def test_twice_the_slit_gives_twice_the_light():
    one, two = (sim.line_width(546.1, sim.setup(1, slit_width=s))[1] for s in (0.1, 0.2))
    assert two / one == pytest.approx(2, abs=0.06)


def test_second_rainbow_and_camera_give_thinner_lines():
    first, second, camera = (sim.line_width(546.1, sim.setup(n))[0] for n in (1, 2, 3))
    assert 0.45 < first < 0.57
    assert 0.18 < second < 0.25
    assert 0.10 < camera < 0.15


def test_turned_grooves_make_lines_wide():
    good, turned = (sim.line_width(546.1, sim.setup(2, groove_turn=t))[0] for t in (0, 3))
    assert turned > 1.7 * good


def test_red_beyond_the_second_rainbow_does_not_arrive():
    assert sim.photograph(700.0, sim.setup(2))[0].size == 0


@pytest.mark.parametrize("number", [1, 2])
def test_calibration_finds_lines_that_were_not_used(number):
    d = sim.setup(number, dvd_turn=0.8, track_nm=741.5, distortion=0.02)          # built a bit wrong
    lamp = sim.MERCURY + sim.NEON
    numbers = sim.calibrate([sim.line_place(w, d) for w in lamp], lamp, d)
    hidden = [500.0, 589.3, 611.0]
    found = sim.to_nm([sim.line_place(w, d) for w in hidden], numbers, d)
    assert np.abs(found - hidden).max() < 0.03


@pytest.mark.parametrize("number", [1, 2])
def test_green_line_corrects_a_turned_phone(number):
    lamp, before, after = sim.MERCURY + sim.NEON, sim.setup(number), sim.setup(number, detector_turn=0.06)
    numbers = sim.calibrate([sim.line_place(w, before) for w in lamp], lamp, before)
    place = sim.line_place(589.3, after)
    better = sim.correct_turn(numbers, sim.line_place(sim.GREEN, after), before)
    assert abs(sim.to_nm(place, numbers, before) - 589.3) > 0.2
    assert abs(sim.to_nm(place, better, before) - 589.3) < 0.03
