from zeitnehmung.config import Config, StartSound
from zeitnehmung.rating import Rating
from zeitnehmung.results import PracticeStore, load_practice
from zeitnehmung.run_controller import Kind, Phase
from zeitnehmung.session import Session
from zeitnehmung.sound import SoundPort

S = 1_000_000_000


class Recorder(SoundPort):
    def __init__(self):
        self.calls = []

    def play_start(self, index):
        self.calls.append(("start", index))

    def stop_start(self):
        self.calls.append(("stop",))

    def play_feedback(self, rating):
        self.calls.append(("feedback", rating))


def make(tmp_path, **cfg_changes):
    cfg = Config()
    cfg.storage.data_dir = str(tmp_path)
    for k, v in cfg_changes.items():
        setattr(cfg, k, v)
    snd = Recorder()
    session = Session(cfg, PracticeStore.open_new(tmp_path), snd)
    return session, snd


def full_run(session, t0, duration_s):
    """Press, let the start command play, stop after duration_s; returns the stop outcome."""
    session.toggle(t0)
    t_start = t0 + (session._sound_ns() or 0)
    session.tick(t_start)
    return session.toggle(t_start + duration_s * S)


def test_repo_start_sounds_are_found(tmp_path):
    session, _ = make(tmp_path)
    assert session.notices == []
    assert len(session.sounds) == 2
    assert session.sounds[0].duration_ns > 1 * S


def test_full_run_rates_stores_and_plays(tmp_path):
    session, snd = make(tmp_path)
    out = full_run(session, 0, 36)
    assert out.kind == Kind.FINISHED and out.duration_ms == 36_000
    assert snd.calls == [("start", 0), ("feedback", Rating.GOOD)]
    state = session.screen_state(100 * S)
    assert state.phase == Phase.FINISHED
    assert state.display_ms == 36_000 and state.last_is_best and state.shown_run == 1
    p = load_practice(session.store.path)
    assert [(r.duration_ms, r.start_sound, r.threshold_s) for r in p.runs] == [
        (36_000, session.sounds[0].wav, 40)]


def test_start_sound_off_records_none(tmp_path):
    session, snd = make(tmp_path)
    session.set_start_sound(False)
    full_run(session, 0, 41)
    assert snd.calls == [("feedback", Rating.NEUTRAL)]
    assert load_practice(session.store.path).runs[0].start_sound == "none"


def test_cancel_stops_sound_and_records_nothing(tmp_path):
    session, snd = make(tmp_path)
    session.toggle(0)
    assert session.toggle(1 * S).kind == Kind.CANCELLED
    assert snd.calls == [("start", 0), ("stop",)]
    assert not session.store.path.exists()
    assert session.screen_state(2 * S).info == "Lauf abgebrochen"


def test_discarded_run_shows_info_and_no_file(tmp_path):
    session, _ = make(tmp_path)
    session.set_start_sound(False)
    session.toggle(0)
    session.toggle(5 * S)
    state = session.screen_state(6 * S)
    assert "verworfen" in state.info and state.display_ms == 5_000
    assert not session.store.path.exists()


def test_better_than_mean_uses_mean_including_current(tmp_path):
    session, snd = make(tmp_path)
    session.set_start_sound(False)
    full_run(session, 0, 42)            # mean 42   -> in band, not below mean
    full_run(session, 100 * S, 41)      # mean 41.5 -> 41 < 41.5
    assert snd.calls[-1] == ("feedback", Rating.BETTER_THAN_MEAN)


def test_penalty_and_delete_are_persisted(tmp_path):
    session, _ = make(tmp_path)
    session.set_start_sound(False)
    full_run(session, 0, 38)
    full_run(session, 100 * S, 36)
    session.toggle_penalty(2)
    assert session.screen_state(0).best_ms == 38_000
    session.select_run(1)
    session.delete(1)
    assert session.selected_run == 2     # newest remaining run
    p = load_practice(session.store.path)
    assert [(r.run_id, r.penalty) for r in p.runs] == [(2, True)]


def test_last_run_is_selected_automatically(tmp_path):
    session, _ = make(tmp_path)
    session.set_start_sound(False)
    assert session.selected_run is None
    full_run(session, 0, 38)
    assert session.selected_run == 1
    session.select_run(1)
    full_run(session, 100 * S, 39)
    assert session.selected_run == 2
    session.toggle_penalty(session.selected_run)   # one click right after the run
    assert session.practice.get(2).penalty


def test_selection_stays_on_cancel_and_discard(tmp_path):
    session, _ = make(tmp_path)
    session.set_start_sound(False)
    full_run(session, 0, 38)
    full_run(session, 100 * S, 39)
    session.select_run(1)
    session.toggle(200 * S)
    session.toggle(201 * S)              # discarded, under 10 s
    session.set_start_sound(True)
    session.toggle(300 * S)
    session.toggle(301 * S)              # cancelled during start command
    assert session.selected_run == 1


def test_unknown_run_does_not_clear_selection(tmp_path):
    session, _ = make(tmp_path)
    session.set_start_sound(False)
    full_run(session, 0, 38)
    session.select_run(99)
    assert session.selected_run == 1


def test_deleting_last_remaining_run_clears_selection(tmp_path):
    session, _ = make(tmp_path)
    session.set_start_sound(False)
    full_run(session, 0, 38)
    session.delete(1)
    assert session.selected_run is None


def test_deleting_shown_run_clears_result(tmp_path):
    session, _ = make(tmp_path)
    session.set_start_sound(False)
    full_run(session, 0, 38)
    session.delete(1)
    state = session.screen_state(0)
    assert state.shown_run is None and state.last_rating is None and state.display_ms == 0


def test_list_actions_blocked_while_running(tmp_path):
    session, _ = make(tmp_path)
    session.set_start_sound(False)
    full_run(session, 0, 38)
    session.toggle(100 * S)
    session.delete(1)
    session.set_threshold(30)
    session.next_sound()
    assert len(session.practice.runs) == 1 and session.threshold_s == 40 and session.sound_index == 0


def test_threshold_is_clamped_and_stored_per_run(tmp_path):
    session, _ = make(tmp_path)
    session.set_threshold(99)
    assert session.threshold_s == 60
    session.set_threshold(35)
    session.set_start_sound(False)
    full_run(session, 0, 34)
    assert load_practice(session.store.path).runs[0].threshold_s == 35


def test_restart_starts_new_practice(tmp_path):
    session, _ = make(tmp_path)
    session.set_start_sound(False)
    full_run(session, 0, 38)
    again, _ = make(tmp_path)
    assert again.store.number == session.store.number + 1


def test_missing_wav_is_reported_and_skipped(tmp_path):
    sounds = [StartSound("Fehlt", "missing.wav"), Config().start_sounds[0]]
    session, _ = make(tmp_path, start_sounds=sounds)
    assert len(session.sounds) == 1
    assert any("missing.wav" in n for n in session.notices)


def test_no_sounds_forces_start_without_sound(tmp_path):
    session, snd = make(tmp_path, start_sounds=[StartSound("Fehlt", "missing.wav")])
    assert not session.start_sound_on
    assert session.toggle(0).kind == Kind.RUNNING
    assert snd.calls == []


def test_storage_failure_keeps_times_in_memory(tmp_path):
    blocker = tmp_path / "file"
    blocker.write_text("x")
    cfg = Config()
    session = Session(cfg, PracticeStore(blocker, 1))
    session.set_start_sound(False)
    full_run(session, 0, 38)
    assert len(session.practice.runs) == 1
    assert "Speichern fehlgeschlagen" in session.screen_state(0).notice


def test_audio_latency_shifts_start(tmp_path):
    cfg = Config()
    cfg.timing.audio_latency_ms = 50
    session = Session(cfg, PracticeStore.open_new(tmp_path))
    session.toggle(0)
    wav_ns = session.sounds[0].duration_ns
    assert session.controller.t_start_ns == wav_ns + 50_000_000
