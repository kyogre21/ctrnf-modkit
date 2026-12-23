# Tests du CTRNF Mod Kit, sans le jeu. Lancer depuis le dossier modkit : python -m pytest -q tests
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
for sub in ("modkit", "randomizer", "autocollants"):
    if str(ROOT / sub) not in sys.path:
        sys.path.insert(0, str(ROOT / sub))


# Garde-fou : un test ne range ni n'écrit jamais d'archive dans le vrai dossier du jeu (arrivé le 23/12/2026 par la
# recette de l'exe, qui reprend les vrais réglages du kit). AssertionError : le kit ne l'attrape pas.
import tempfile  # noqa: E402

from ctrnf_rando import archives  # noqa: E402


def _only_in_temp(function):
    def checked(folder, *args, **kwargs):
        if not Path(folder).resolve().is_relative_to(Path(tempfile.gettempdir()).resolve()):
            raise AssertionError(f"test sur un vrai dossier de jeu : {folder}")
        return function(folder, *args, **kwargs)
    return checked


archives.migrate = _only_in_temp(archives.migrate)
archives.install = _only_in_temp(archives.install)
