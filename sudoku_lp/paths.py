"""Project layout and artifact lookup.

Inputs live in data/, experiment outputs in results/stepNN/ (the research-log step that
first reports them), audits in results/audit/, exported proof packages in certificates/
(the generated forum packages in certificates/forum_sample/, kept out of Git) and
reference material in docs/.

Scripts name artifacts by their file name only, as before the reorganisation, and
artifact(name) finds the file wherever it lives. A name that does not exist yet resolves
to results/unsorted/; move such a file into its step folder when the step is logged.
"""
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data"
RESULTS = ROOT / "results"
CERTIFICATES = ROOT / "certificates"
FORUM_PACKAGES = CERTIFICATES / "forum_sample"
DOCS = ROOT / "docs"
UNSORTED = RESULTS / "unsorted"

_index = None


def _build_index():
    folders = [DATA, CERTIFICATES, DOCS, RESULTS] + sorted(p for p in RESULTS.glob("*") if p.is_dir())
    index = {}
    for folder in folders:
        for path in folder.glob("*"):
            if path.is_file():
                if path.name in index:
                    raise RuntimeError(f"artifact name {path.name} is ambiguous: {index[path.name]} and {path}")
                index[path.name] = path
    return index


def artifact(name):
    """Path of an artifact given by bare file name; paths with a folder are returned unchanged."""
    global _index
    name = Path(name)
    if name.is_absolute() or len(name.parts) > 1:
        return name
    if _index is None:
        _index = _build_index()
    if name.name in _index:
        return _index[name.name]
    UNSORTED.mkdir(parents=True, exist_ok=True)
    return UNSORTED / name.name


def artifact_glob(pattern):
    """All indexed artifacts whose file name matches the glob pattern, sorted by name."""
    global _index
    if _index is None:
        _index = _build_index()
    return sorted((p for n, p in _index.items() if Path(n).match(pattern)), key=lambda p: p.name)


def step_dir(step):
    """Output folder for a research-log step (created on demand)."""
    folder = RESULTS / f"step{int(step):02d}"
    folder.mkdir(parents=True, exist_ok=True)
    return folder
