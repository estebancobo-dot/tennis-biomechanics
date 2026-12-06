import numpy as np

from tennisbio.outcome import crossed_net, shot_outcome


def test_outcomes():
    on = np.array([10.0, 11.4])                                   # her hit, opponent's return
    assert shot_outcome(10.0, True, 10.8, None, on, 30.0, True) == "rally"
    assert shot_outcome(10.0, False, 10.8, None, on, 30.0, True) == "out"
    quiet = np.array([10.0, 10.8])                                # only her hit and her ball's bounce
    assert shot_outcome(10.0, True, 10.8, None, quiet, 13.0, True) == "winner"
    assert shot_outcome(10.0, None, None, None, quiet, 12.0, False) == "net"
    assert shot_outcome(10.0, None, None, None, on, 30.0, True) == "rally"
    assert shot_outcome(10.0, True, 10.8, 11.4, quiet, 13.0, True) == "rally"


def test_crossed_net():
    ball = np.full((40, 2), np.nan)
    ball[:, 1] = np.linspace(800, 0, 40)                        # goes up the image past the net row 400
    assert crossed_net(ball, 5, 25, 400) is True
    ball[:, 1] = np.linspace(800, 450, 40)                      # still on its way when the window ends: unknown
    assert crossed_net(ball, 5, 25, 400) is None
    ball[:, 1] = np.r_[np.linspace(800, 450, 18), np.linspace(460, 600, 22)]   # up to the net and back: the net
    assert crossed_net(ball, 5, 25, 400) is False
    assert crossed_net(None, 5, 25, 400) is None


def test_a_ball_lost_on_its_way_is_not_a_ball_in_the_net():
    """#244 (informe_17): 16 of the 21 errors that disagreed with the scoreboard were «net» on points she won. A track that
    ends on the way to the net (a fast ball, small beyond it) says nothing; one seen coming back says net. Far side too."""
    ball = np.full((40, 2), np.nan)
    ball[6:16, 1] = np.linspace(800, 470, 10)                   # seen for 10 frames, then lost before the net row 400
    assert crossed_net(ball, 5, 25, 400) is None
    on, why = np.array([10.0]), {}
    assert shot_outcome(10.0, None, None, None, on, 12.0, None, why=why) is None and "by" not in why
    far = np.full((40, 2), np.nan)
    far[6:20, 1] = np.r_[np.linspace(100, 390, 8), np.linspace(385, 360, 6)]   # far side: comes down, stops, goes back
    assert crossed_net(far, 5, 25, 400, side="far") is False
    far[6:20, 1] = np.linspace(100, 500, 14)
    assert crossed_net(far, 5, 25, 400, side="far") is True


def test_what_decided_the_outcome_is_kept():
    """M7 (informe_16: winner recall 2 %): each outcome says which reading decided it, for the comparison with F3Set."""
    from tennisbio.outcome import BY

    on, quiet = np.array([10.0, 11.4]), np.array([10.0, 10.8])
    cases = [((10.0, False, 10.8, None, on, 30.0, True), "out", "bounce_out"),
             ((10.0, None, None, None, quiet, 12.0, False), "net", "net"),
             ((10.0, True, 10.8, 11.4, quiet, 13.0, True), "rally", "opp_hit"),
             ((10.0, True, 10.8, None, on, 30.0, True), "rally", "sound"),
             ((10.0, True, 10.8, None, quiet, 13.0, True), "winner", "not_returned")]
    for args, oc, by in cases:
        why = {}
        assert shot_outcome(*args, why=why) == oc and why["by"] == by and by in BY
