"""Noms des textures d'autocollants et d'icônes, et reconnaissance de notre archive, sans numpy ni Pillow (le Mod Kit
s'en sert pour son état des fichiers sans charger la partie images)."""
from pathlib import Path
import struct

from . import iga

OURS = 'update3.pak'
ARCHIVES = ('stickers.pak', 'update.pak', 'update2.pak')  # de la plus ancienne à la plus récente
STICKER = ('textures/ColorMap,textures@!actors!Octane!Vehicles!Stickers!', '`tga,111.igz')
ICON = ('textures/GuiStandard_diffuse,textures@!ui!Octane!Customization!Icons!octane_ui_custo_ico_kart_sticker_',
        '`tga,101.igz')
ICON_TAG = 'ico_'  # nom court des icônes du menu : ico_<n> (ex. ico_133 = drapeau France)
# update3.pak est partagé avec le Mod Kit (0.3.4) : ses fichiers à lui, que cet outil garde toujours (mêmes noms que
# ctrnf_rando.archives.KIT_NAMES ; un test du kit vérifie qu'ils sont identiques).
KIT_NAMES = frozenset((
    'vsc/UI/Octane_Minimap_HUB/Octane_Minimap_HUB_Race_Pad_Icon.igz',
    'vsc/UI/Octane_EndRaceMenu/Octane_EndRaceMenu_Root.igz',
    'vsc/UI/Octane_EndRaceMenu/Octane_EndRaceMenu_Continue.igz',
    'ui/Octane_EndRaceMenu.igz',
))
# Le jeu lit update3.pak, update4.pak… et s'arrête au premier absent : jusqu'au kit 0.3.3, un « bouche-trou » (ce
# fichier du jeu, recopié à l'identique) tenait la place de update3.pak devant les archives du kit.
FILLER = ('update2.pak', 'models/LevelAssets/Basic/box.hkx')


def short(name):
    """Nom court d'une texture d'autocollant ou d'icône, ou None."""
    for (start, end), tag in ((STICKER, ''), (ICON, ICON_TAG)):
        if name.startswith(start) and name.endswith(end):
            return tag + name[len(start):-len(end)]
    return None


def is_filler(path):
    """L'archive en `path` est-elle un bouche-trou du Mod Kit (remplaçable par nos autocollants) ?"""
    try:
        with iga.Archive(Path(path)) as a:
            return list(a.names) == [FILLER[1]]
    except (OSError, ValueError, IndexError, struct.error):
        return False


def is_ours(path):
    """L'archive en `path` a-t-elle nos autocollants ou icônes, et sinon rien que des fichiers du Mod Kit ?"""
    try:
        with iga.Archive(Path(path)) as a:
            return any(short(n) for n in a.names) and all(short(n) or n in KIT_NAMES for n in a.names)
    except (OSError, ValueError, IndexError, struct.error):
        return False


def remove_stickers(path):
    """Retire nos autocollants de l'archive en `path` ; les fichiers du Mod Kit y restent, et sans eux elle disparaît."""
    path = Path(path)
    with iga.Archive(path) as a:
        files = {n: a.read(n) for n in a.names if not short(n)}
    if files:
        iga.write(files, path)
    else:
        path.unlink()
