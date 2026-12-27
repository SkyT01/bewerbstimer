from zeitnehmung.run_controller import Kind, Phase, RunController

S = 1_000_000_000
SOUND = 5 * S


def test_valid_run_with_start_sound():
    c = RunController(min_valid_ms=10_000)
    assert c.toggle(0, SOUND).kind == Kind.SOUND_STARTED
    assert c.phase == Phase.START_SOUND
    assert c.tick(SOUND - 1).kind == Kind.IGNORED
    assert c.tick(SOUND).kind == Kind.RUNNING
    assert c.elapsed_ms(SOUND + 12_345_678_901) == 12_345
    out = c.toggle(SOUND + 38_127_999_999, SOUND)
    assert out.kind == Kind.FINISHED and out.duration_ms == 38_127   # truncated, not rounded
    assert c.phase == Phase.FINISHED


def test_run_below_minimum_is_discarded():
    c = RunController(min_valid_ms=10_000)
    c.toggle(0, None)
    out = c.toggle(9_999 * 1_000_000, None)
    assert out.kind == Kind.DISCARDED and out.duration_ms == 9_999
    assert c.phase == Phase.IDLE


def test_exactly_minimum_is_valid():
    c = RunController(min_valid_ms=10_000)
    c.toggle(0, None)
    assert c.toggle(10 * S, None).kind == Kind.FINISHED


def test_press_during_start_sound_cancels():
    c = RunController(min_valid_ms=10_000)
    c.toggle(0, SOUND)
    assert c.toggle(2 * S, SOUND).kind == Kind.CANCELLED
    assert c.phase == Phase.IDLE


def test_start_sound_off_starts_clock_at_press():
    c = RunController(min_valid_ms=10_000)
    assert c.toggle(7 * S, None).kind == Kind.RUNNING
    assert c.toggle(47 * S, None).duration_ms == 40_000


def test_start_button_ignored_while_busy_and_stop_ignored_when_idle():
    c = RunController(min_valid_ms=10_000)
    assert c.stop(0).kind == Kind.IGNORED
    c.start(0, None)
    assert c.start(1 * S, None).kind == Kind.IGNORED
    assert c.stop(20 * S).kind == Kind.FINISHED
    assert c.stop(21 * S).kind == Kind.IGNORED


def test_new_run_from_finished():
    c = RunController(min_valid_ms=10_000)
    c.toggle(0, None)
    c.toggle(20 * S, None)
    assert c.toggle(30 * S, SOUND).kind == Kind.SOUND_STARTED


def test_stop_after_sound_end_before_tick_counts_as_stop():
    c = RunController(min_valid_ms=0)
    c.toggle(0, SOUND)
    out = c.stop(SOUND + 500_000_000)       # tick() has not run yet
    assert out.kind == Kind.FINISHED and out.duration_ms == 500


def test_start_progress():
    c = RunController(min_valid_ms=10_000)
    c.toggle(0, 4 * S)
    assert c.start_progress(1 * S) == 0.25
    c.tick(4 * S)
    assert c.start_progress(5 * S) == 0.0
