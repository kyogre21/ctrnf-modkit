"""Petites archives à nous, que le jeu cherche au démarrage dans le dossier `archives` du jeu, à côté des siennes :
elles remplacent quelques scripts du jeu sans toucher à ses fichiers (supprimer l'archive remet le jeu d'origine).

- `update3.pak` (avec les récompenses mélangées) : la mini-carte du hub ne coche un portail de course que quand ses
  3 paliers de relique sont gagnés (chaque palier est un lieu à part ; le jeu cochait dès le premier).
- `update_hub3.pak` (confort « podiums ») : l'écran « appuyez pour passer » du podium s'ouvre dès le début, l'animation
  du podium garde sa vitesse (après elle, le podium garde sa dernière pose).
- `update3.pak` aussi (confort « Recommencer / Continuer ») : menu de fin des courses relique (voir relic_menu.py).

Chaque script est lu dans l'archive du jeu du joueur, vérifié (empreinte SHA-256) et modifié ; aucun fichier du jeu
n'est copié dans ce dépôt.

`update3.pak` est partagé avec l'outil des autocollants (ctrnf-stickers) : chacun n'y ajoute et n'y retire que ses
fichiers. C'est la SEULE place de la chaîne updateN que le kit prend : le port OCTR (v0.9.9) livre ses propres contenus
dans `update4.pak` et les abandonne tous si ce fichier existe déjà dans le dossier du jeu (plantages en ligne du
23/12/2026), alors qu'il décale ses archives derrière un `update3.pak` présent. Jusqu'au kit 0.3.3, la mini-carte était
dans `update4.pak` et les reliques dans `update5.pak` : migrate() les reprend.
"""
import hashlib
import lzma
from pathlib import Path
import struct

from . import relic_menu
from .i18n import tr

SECTOR = 0x800
CHUNK = 0x8000
FULL = "temporary/octane/data/ps4/output/"  # préfixe des noms complets dans les archives du jeu


class Script:
    def __init__(self, archive, source, name, sha256, changes):
        self.archive = archive    # notre archive
        self.source = source      # archive du jeu qui contient le script d'origine
        self.name = name
        self.sha256 = sha256      # empreinte du script d'origine (jeu v1.21)
        self.changes = changes    # [(position dans le fichier, octet d'origine, nouvel octet)]
        self.names = [name]

    def files(self, folder):
        """{nom: contenu} de notre archive, d'après les archives du jeu dans `folder`."""
        return {self.name: patched(self, extract(Path(folder) / self.source, self.name))}


class Bundle:
    """Archive à nous faite de plusieurs fichiers du jeu modifiés par `module.build` (voir relic_menu.py)."""

    def __init__(self, archive, module):
        self.archive = archive
        self.module = module
        self.names = sorted(module.SOURCES)

    def files(self, folder):
        return self.module.build(lambda pak, name: extract(Path(folder) / pak, name))


# Mini-carte : dans le test des reliques (platine, puis or, puis saphir), « gagné » passe au palier suivant et « pas
# gagné » à « pas terminé » (listes de sorties des nœuds platine et or).
KIT = "update3.pak"
LEGACY = ("update4.pak", "update5.pak")  # places du kit jusqu'à la 0.3.3
MINIMAP = Script(KIT, "juicedomain_hub.pak", "vsc/UI/Octane_Minimap_HUB/Octane_Minimap_HUB_Race_Pad_Icon.igz",
                 "64b901d3867b33c42e5b76b33958e341f1af3985d77367b3baeb11a9f72f63ac",
                 [(0x3130, 0x68, 0xf0), (0x3131, 0x0d, 0x10), (0x3138, 0xf0, 0x20), (0x3139, 0x10, 0x08),
                  (0x31d0, 0x68, 0xc8), (0x31d1, 0x0d, 0x0c), (0x31d8, 0xc8, 0x20), (0x31d9, 0x0c, 0x08)])
# Podium : au début du podium, le script enchaîne sur le nœud « animation puis ouverture de l'écran », qui joue
# l'animation du podium (au lieu de sa boucle) sans boucler.
PODIUM = Script("update_hub3.pak", "update_hub2.pak", "vsc/Octane/H100_Hub/Hub_Start_Event_Chain.igz",
                "ee4e89b606b2ab11a445a3ab9ac6951abe67643a74b5de020a2b145b625bf477",
                [(0x1add4, 0x40, 0xe0), (0x1add5, 0x50, 0x4d), (0x1aec2, 0x01, 0x00), (0x2ce9c, 0xb8, 0xc0),
                 (0x2ce9d, 0x4c, 0x4f)])
SCRIPTS = (MINIMAP, PODIUM)
# Reliques (confort) : « Recommencer / Continuer » à la fin de chaque course relique. Les fichiers de course ne se
# remplacent que par la chaîne updateN (pas par update_hubN).
RELIC = Bundle(KIT, relic_menu)
KIT_NAMES = frozenset(MINIMAP.names) | frozenset(RELIC.names)

# Autocollants et leurs icônes (mêmes noms que ctrnf_stickers.names, que l'exe seul du randomizer n'embarque pas).
STICKERS = ("textures/ColorMap,textures@!actors!Octane!Vehicles!Stickers!",
            "textures/GuiStandard_diffuse,textures@!ui!Octane!Customization!Icons!octane_ui_custo_ico_kart_sticker_")
# Bouche-trou (un fichier du jeu recopié à l'identique, sans effet) : posé jusqu'au kit 0.3.3 dans une place vide avant
# l'une des nôtres. Le kit n'en a plus besoin et les retire.
CHAIN = (KIT,) + LEGACY
FILLER = ("update2.pak", "models/LevelAssets/Basic/box.hkx")


def game_archives(port):
    """Dossier `archives` du jeu, lu dans `launcher.ini` du port (`game_dir`), ou None."""
    ini = Path(port) / "launcher.ini"
    if not ini.is_file():
        return None
    game = ""
    for line in ini.read_text(encoding="utf-8-sig", errors="replace").splitlines():
        key, sep, value = line.strip().partition("=")
        if sep and key.strip() == "game_dir":
            game = value.strip().strip('"')  # clé en double : la dernière compte (comme le kit)
    folder = Path(game) / "archives" if game else None
    return folder if folder and folder.is_dir() else None


def read_archive(path):
    """[(nom court, position, taille, mode)] d'une archive IGA v13, et (secteur, tables des blocs)."""
    with open(path, "rb") as f:
        head = f.read(0x38)
        (magic, version, _, count, sector, _, _, n32, n16, n8, names_pos, names_size, _) = struct.unpack(
            "<4sIIIIIIIIIQII", head)
        if magic != b"IGA\x1a" or version != 13:
            raise ValueError(f"{Path(path).name} : archive inconnue")
        f.read(4 * count)
        entries = [struct.unpack("<IIII", f.read(16)) for _ in range(count)]
        tables = {32: struct.unpack(f"<{n32}I", f.read(4 * n32)), 16: struct.unpack(f"<{n16}H", f.read(2 * n16)),
                  8: struct.unpack(f"<{n8}B", f.read(n8))}
        f.seek(names_pos)
        names = f.read(names_size)
    offsets = struct.unpack_from(f"<{count}I", names)
    files = []
    for i, (low, high, size, mode) in enumerate(entries):
        end = names.index(b"\0", offsets[i])
        short_end = names.index(b"\0", end + 1)
        files.append((names[end + 1:short_end].decode(), low | (high & 0xFF) << 32, size, mode))
    return files, sector, tables


def extract(path, name):
    """Contenu d'un fichier d'une archive IGA (morceaux de 0x8000 octets, LZMA ou non)."""
    files, sector, tables = read_archive(path)
    entry = next((e for e in files if e[0] == name), None)
    if entry is None:
        raise ValueError(f"{name} absent de {Path(path).name}")
    _, pos, size, mode = entry
    with open(path, "rb") as f:
        if mode >> 28 != 2:
            f.seek(pos)
            return f.read(size)
        chunks = -(-size // CHUNK)
        sectors = -(-size // sector) + chunks
        width = 8 if sectors < 0x80 else 16 if sectors < 0x8000 else 32
        flag = 1 << (width - 1)
        blocks = tables[width][mode & 0xFFFFFF:(mode & 0xFFFFFF) + chunks + 1]
        out = bytearray()
        for i in range(chunks):
            f.seek(pos + (blocks[i] & (flag - 1)) * sector)
            want = min(CHUNK, size - i * CHUNK)
            if blocks[i] & flag:
                packed = struct.unpack("<I", f.read(4))[0]
                props = f.read(5)
                lc, rest = props[0] % 9, props[0] // 9
                dec = lzma.LZMADecompressor(lzma.FORMAT_RAW, filters=[{
                    "id": lzma.FILTER_LZMA1, "dict_size": struct.unpack("<I", props[1:])[0],
                    "lc": lc, "lp": rest % 5, "pb": rest // 5}])
                out += dec.decompress(f.read(packed), max_length=want)
            else:
                out += f.read(want)
    return bytes(out)


def fnv1a(text):
    h = 0x811c9dc5
    for c in text.lower().encode():
        h = ((h ^ c) * 0x01000193) & 0xffffffff
    return h


def pak_bytes(files):
    """{nom court: contenu} -> archive IGA v13, fichiers non compressés."""
    names = sorted(files, key=fnv1a)
    count = len(names)
    hashes = [fnv1a(n) for n in names]
    if len(set(hashes)) != count:
        raise ValueError("deux noms de même empreinte")
    div = 0xffffffff // count
    slop = max(abs(i - h // div) for i, h in enumerate(hashes))
    start = -(-(0x38 + 20 * count) // SECTOR) * SECTOR  # après l'en-tête (plus d'un secteur dès 100 fichiers)
    pos, places = start, []
    for n in names:
        places.append(pos)
        pos += -(-len(files[n]) // SECTOR) * SECTOR
    names_at = pos
    offsets, blob = [], b""
    for n in names:
        offsets.append(4 * count + len(blob))
        blob += (FULL + n).encode() + b"\0" + n.encode() + b"\0"
    name_block = struct.pack(f"<{count}I", *offsets) + blob + bytes(4)
    entries = b""
    for i, n in enumerate(names):
        nxt = i + 1 if i + 1 < count else 0xffffff
        entries += struct.pack("<IIII", places[i] & 0xffffffff, nxt << 8 | places[i] >> 32, len(files[n]), 0xffffffff)
    head = struct.pack("<4sIIIIIIIIIQII", b"IGA\x1a", 13, 20 * count, count, SECTOR, div, slop, 0, 0, 0, names_at,
                       len(name_block), 1)
    data = bytearray(head + struct.pack(f"<{count}I", *hashes) + entries).ljust(start, b"\0")
    for i, n in enumerate(names):
        data = data.ljust(places[i], b"\0") + files[n]
    return bytes(data.ljust(names_at, b"\0") + name_block)


def patched(script, data):
    if hashlib.sha256(data).hexdigest() != script.sha256:
        raise ValueError(tr("{file} : version du jeu inattendue (il faut CUSA13795 v1.21)", file=script.name))
    out = bytearray(data)
    for at, old, new in script.changes:
        out[at] = new
    return bytes(out)


def _names(path):
    try:
        return sorted(e[0] for e in read_archive(path)[0])
    except (OSError, ValueError, struct.error):
        return None


def shared(path):
    """L'archive en `path` ne contient-elle que des fichiers du kit (mini-carte, reliques, autocollants) ?"""
    names = _names(path)
    return bool(names) and all(n in KIT_NAMES or n == FILLER[1] or n.startswith(STICKERS) for n in names)


def ours(path, script):
    """L'archive en `path` est-elle la nôtre et contient-elle les fichiers de `script` ? (update3.pak est partagé :
    d'autres fichiers du kit peuvent y être ; ailleurs, rien d'autre que ceux de `script`.)"""
    if script.archive == KIT:
        return shared(path) and set(script.names) <= set(_names(path))
    return _names(path) == sorted(script.names)


def is_filler(path):
    return _names(path) == [FILLER[1]]


def _write(target, files):
    tmp = target.with_suffix(".tmp")  # jamais d'archive à moitié écrite, même si le jeu tourne
    tmp.write_bytes(pak_bytes(files))
    tmp.replace(target)


def _contents(path):
    """{nom: contenu} de notre archive partagée, sans bouche-trou (vide si elle n'existe pas)."""
    return {n: extract(path, n) for n in _names(path) or [] if n != FILLER[1]} if path.exists() else {}


def migrate(folder):
    """Range dans update3.pak les anciennes archives du kit (update4.pak, update5.pak) et retire les bouche-trous
    devenus inutiles. Une archive qui n'est pas entièrement à nous n'est jamais touchée. Rend [(archive, action)]."""
    folder = Path(folder)
    target = folder / KIT
    old = [folder / name for name in LEGACY if (folder / name).exists()]
    if target.exists() and not shared(target):
        return []  # update3.pak d'un autre mod : on ne peut rien y ranger
    done = []
    moved = [p for p in old if _names(p) and set(_names(p)) <= KIT_NAMES]
    if moved:
        files = {}
        for path in moved:
            files.update(_contents(path))
        files.update(_contents(target))  # ce qui est déjà dans update3.pak est le plus récent
        _write(target, files)
    for path in old:
        if path in moved or is_filler(path):
            path.unlink()
            done.append((path.name, "rangée dans update3.pak" if path in moved else "bouche-trou retiré"))
    if target.exists() and is_filler(target) and not (folder / LEGACY[0]).exists():
        target.unlink()
        done.append((KIT, "bouche-trou retiré"))
    return done


def install(folder, wanted, managed=SCRIPTS):
    """Écrit (ou retire) nos archives dans le dossier `archives` du jeu. wanted : scripts voulus ; managed : scripts
    dont on s'occupe (les autres ne sont pas touchés : podiums rapides réglés par Confort.xml, voir comfort.py).
    Rend [(archive, « posée » | « retirée »…)]. Une archive du même nom qui n'est pas la nôtre n'est jamais touchée."""
    folder = Path(folder)
    done = migrate(folder)
    for script in managed:
        target = folder / script.archive
        kit = script.archive == KIT
        if target.exists() and not (shared(target) if kit else ours(target, script)):
            if script in wanted:
                raise ValueError(tr("{file} existe déjà et n'est pas une archive du randomizer : rien n'est écrit", file=target))
            continue
        if script in wanted:
            files = _contents(target) if kit else {}
            files.update(script.files(folder))
            _write(target, files)
            done.append((script.archive, "posée"))
        elif target.exists() and ours(target, script):
            files = {n: d for n, d in _contents(target).items() if n not in script.names} if kit else {}
            if files:
                _write(target, files)
            else:
                target.unlink()
            done.append((script.archive, "retirée"))
    return done
