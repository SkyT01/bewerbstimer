"""Load config.toml. A broken or missing file never stops the app: defaults are
used and a notice is returned for the UI banner (docs/architektur.md, section 5).
"""

import os
import tomllib
from dataclasses import dataclass, field, fields
from pathlib import Path
from typing import List, Tuple

DEFAULT_PATH = Path("/etc/zeitnehmung/config.toml")
REPO_ASSETS = Path(__file__).resolve().parents[2] / "assets"


@dataclass
class Timing:
    min_valid_s: int = 10
    rearm_ms: int = 500
    audio_latency_ms: int = 30   # measured on the Pi 2B (O4)


@dataclass
class RatingCfg:
    threshold_default_s: int = 40
    threshold_min_s: int = 15
    threshold_max_s: int = 60
    margin_s: int = 3


@dataclass
class Gpio:
    buzzer_bcm: int = 24


@dataclass
class Audio:
    device: str = "plughw:CARD=Headphones"
    good: str = "applause.wav"
    bad: str = "bad.wav"
    better_than_mean: str = "anton.wav"


@dataclass
class Storage:
    data_dir: str = "/data/zeitnehmung"


@dataclass
class Export:
    helper: str = "/usr/local/sbin/zeitnehmung-usb"   # run with sudo -n (deploy/sudoers)


@dataclass
class Paths:
    assets_dir: str = str(REPO_ASSETS)


@dataclass
class StartSound:
    name: str
    wav: str
    icon: str = ""


def _default_sounds() -> list:
    return [
        StartSound("Angriffsbefehl LFLB (Bronze/Silber)",
                   "4.3.038_AID_FLA_Bronze_Silber_Angriffsbefehl_LFLB.wav", "OOE_klein.png"),
        StartSound("Staffel Start Aktiv (synchron)",
                   "4.3.038_AID_FLA_Bronze_Silber_Start_Aktiv_Staffel_synchron.wav", "OOE_Staffel.png"),
    ]


@dataclass
class Config:
    timing: Timing = field(default_factory=Timing)
    rating: RatingCfg = field(default_factory=RatingCfg)
    gpio: Gpio = field(default_factory=Gpio)
    audio: Audio = field(default_factory=Audio)
    storage: Storage = field(default_factory=Storage)
    export: Export = field(default_factory=Export)
    paths: Paths = field(default_factory=Paths)
    start_sounds: list = field(default_factory=_default_sounds)

    @property
    def audio_dir(self) -> Path:
        return Path(self.paths.assets_dir) / "audio"

    @property
    def img_dir(self) -> Path:
        return Path(self.paths.assets_dir) / "img"


_SECTIONS = {"timing": Timing, "rating": RatingCfg, "gpio": Gpio, "audio": Audio,
             "storage": Storage, "export": Export, "paths": Paths}


def config_path() -> Path:
    return Path(os.environ.get("ZEITNEHMUNG_CONFIG", DEFAULT_PATH))


def load(path: Path = None) -> Tuple[Config, List[str]]:
    """Returns the config and a list of notices (German, for the UI)."""
    path = Path(path) if path else config_path()
    try:
        with open(path, "rb") as f:
            data = tomllib.load(f)
    except FileNotFoundError:
        return Config(), [f"Konfiguration {path} fehlt – Standardwerte aktiv"]
    except (OSError, tomllib.TOMLDecodeError) as exc:
        return Config(), [f"Konfiguration fehlerhaft ({exc}) – Standardwerte aktiv"]
    return from_dict(data)


def from_dict(data: dict) -> Tuple[Config, List[str]]:
    cfg = Config()
    notes: List[str] = []
    for key, value in data.items():
        if key == "start_sounds":
            continue
        cls = _SECTIONS.get(key)
        if cls is None or not isinstance(value, dict):
            notes.append(f"Konfiguration: unbekannter Abschnitt [{key}] ignoriert")
            continue
        setattr(cfg, key, _section(cls, key, value, notes))
    if "start_sounds" in data:
        sounds = _sounds(data["start_sounds"], notes)
        if sounds:
            cfg.start_sounds = sounds
        else:
            notes.append("Konfiguration: keine gültigen Startbefehle – Standardbefehle aktiv")
    _check_ranges(cfg, notes)
    return cfg, notes


def _section(cls, name: str, values: dict, notes: list):
    obj = cls()
    types = {f.name: type(getattr(obj, f.name)) for f in fields(cls)}
    for key, value in values.items():
        expected = types.get(key)
        if expected is None:
            notes.append(f"Konfiguration: unbekannter Wert {name}.{key} ignoriert")
        elif type(value) is not expected:  # bool is not accepted as int
            notes.append(f"Konfiguration: {name}.{key} hat falschen Typ – Standardwert")
        else:
            setattr(obj, key, value)
    return obj


def _sounds(items, notes: list) -> list:
    sounds = []
    if not isinstance(items, list):
        notes.append("Konfiguration: start_sounds muss eine Liste sein")
        return sounds
    for i, item in enumerate(items, start=1):
        ok = (isinstance(item, dict) and isinstance(item.get("name"), str)
              and isinstance(item.get("wav"), str) and isinstance(item.get("icon", ""), str))
        if ok:
            sounds.append(StartSound(item["name"], item["wav"], item.get("icon", "")))
        else:
            notes.append(f"Konfiguration: Startbefehl Nr. {i} ungültig, übersprungen")
    return sounds


def _check_ranges(cfg: Config, notes: list) -> None:
    r = cfg.rating
    if not (0 < r.threshold_min_s <= r.threshold_default_s <= r.threshold_max_s) or r.margin_s < 0:
        notes.append("Konfiguration: Zielzeit-Bereich ungültig – Standardwerte")
        cfg.rating = RatingCfg()
    t = cfg.timing
    if t.min_valid_s < 0 or t.rearm_ms < 0 or t.audio_latency_ms < 0:
        notes.append("Konfiguration: negative Zeitwerte – Standardwerte")
        cfg.timing = Timing()
