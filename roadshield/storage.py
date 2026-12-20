"""Guard every project artifact against missing or redirected USB storage."""
import os
from pathlib import Path

SUBDIRS = (
    "data/raw", "data/processed", "data/sample", "simulation/experiments",
    "simulation/trajectories", "simulation/conflicts", "models/trained",
    "models/checkpoints", "cache", "tmp", "logs", "results", "exports",
)


def root() -> Path:
    value = os.getenv("ROADSHIELD_STORAGE_ROOT")
    if not value:
        env = Path(__file__).resolve().parent.parent / ".env"
        if env.exists():
            for line in env.read_text().splitlines():
                if line.startswith("ROADSHIELD_STORAGE_ROOT="):
                    value = line.partition("=")[2].strip().strip('"\'')
    if not value:
        raise RuntimeError("Set ROADSHIELD_STORAGE_ROOT to the dedicated USB workspace")
    path = Path(value).expanduser()
    if not path.is_absolute() or path.is_symlink() or not path.is_dir():
        raise RuntimeError("USB workspace is absent or redirected")
    if any(ancestor.is_symlink() for ancestor in (path,*path.parents)):
        raise RuntimeError("Symlink in USB workspace path is prohibited")
    mount = Path(os.path.ismount(path) and path or path.parent)
    while mount != mount.parent and not mount.is_mount():
        mount = mount.parent
    if mount == Path("/") or path.resolve() == mount.resolve():
        raise RuntimeError("Workspace must be inside a mounted external filesystem")
    if not path.name.startswith("RoadShield_AI_Workspace_"):
        raise RuntimeError("Workspace name does not identify a new RoadShield directory")
    return path.resolve(strict=True)


def location(relative: str, create_parent: bool = False) -> Path:
    base = root()
    rel = Path(relative)
    if rel.is_absolute() or ".." in rel.parts or not rel.parts:
        raise ValueError("Unsafe artifact path")
    candidate = base / rel
    cursor = base
    for part in rel.parts:
        cursor = cursor / part
        if cursor.is_symlink():
            raise RuntimeError("Symlink inside USB workspace is prohibited")
    if create_parent:
        candidate.parent.mkdir(parents=True, exist_ok=True)
    if not candidate.parent.resolve().is_relative_to(base):
        raise RuntimeError("Artifact escapes USB workspace")
    return candidate


def free_bytes() -> int:
    stat = os.statvfs(root())
    return stat.f_bavail * stat.f_frsize


def prepare_environment() -> None:
    for name in SUBDIRS:
        location(name, True).mkdir(exist_ok=True)
    os.environ["TMPDIR"] = str(location("tmp"))
    os.environ["PIP_CACHE_DIR"] = str(location("cache/pip", True))
    os.environ["XDG_CACHE_HOME"] = str(location("cache/xdg", True))

