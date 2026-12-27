from zeitnehmung.config import Config, from_dict, load


def test_missing_file_gives_defaults_and_notice(tmp_path):
    cfg, notes = load(tmp_path / "nope.toml")
    assert cfg == Config()
    assert len(notes) == 1 and "fehlt" in notes[0]


def test_invalid_toml_gives_defaults_and_notice(tmp_path):
    path = tmp_path / "bad.toml"
    path.write_text("[timing\nmin_valid_s = ")
    cfg, notes = load(path)
    assert cfg == Config()
    assert "fehlerhaft" in notes[0]


def test_partial_file_keeps_other_defaults(tmp_path):
    path = tmp_path / "c.toml"
    path.write_text("[rating]\nthreshold_default_s = 35\n")
    cfg, notes = load(path)
    assert notes == []
    assert cfg.rating.threshold_default_s == 35
    assert cfg.rating.margin_s == 3
    assert cfg.timing.min_valid_s == 10


def test_wrong_type_and_unknown_keys_are_reported():
    cfg, notes = from_dict({"timing": {"min_valid_s": "10", "rearm_ms": True, "foo": 1},
                            "bogus": {}})
    assert cfg.timing.min_valid_s == 10 and cfg.timing.rearm_ms == 500
    assert len(notes) == 4


def test_invalid_threshold_range_falls_back():
    cfg, notes = from_dict({"rating": {"threshold_min_s": 50, "threshold_default_s": 40}})
    assert cfg.rating.threshold_min_s == 15
    assert notes


def test_start_sounds_parsed_and_invalid_skipped():
    cfg, notes = from_dict({"start_sounds": [
        {"name": "A", "wav": "a.wav", "icon": "a.png"},
        {"name": "B"},
        {"name": "C", "wav": "c.wav"},
    ]})
    assert [(s.name, s.icon) for s in cfg.start_sounds] == [("A", "a.png"), ("C", "")]
    assert len(notes) == 1


def test_no_valid_start_sounds_keeps_defaults():
    cfg, notes = from_dict({"start_sounds": [{"name": 1}]})
    assert cfg.start_sounds == Config().start_sounds
    assert len(notes) == 2


def test_deploy_config_template_loads_cleanly():
    from pathlib import Path
    template = Path(__file__).resolve().parents[1] / "deploy" / "config.toml"
    cfg, notes = load(template)
    assert notes == []
    assert len(cfg.start_sounds) >= 2


def test_template_start_sounds_exist_at_44k_with_icons():
    import wave
    from pathlib import Path
    template = Path(__file__).resolve().parents[1] / "deploy" / "config.toml"
    cfg, _ = load(template)
    assert len(cfg.start_sounds) == 9          # 2 current + 7 from V1.13 (E18)
    for s in cfg.start_sounds:
        with wave.open(str(cfg.audio_dir / s.wav), "rb") as w:
            assert w.getframerate() == 44100, s.wav     # one latency value for all (O4)
            assert w.getsampwidth() == 2, s.wav
        assert (cfg.img_dir / s.icon).is_file(), s.icon
