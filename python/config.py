"""
Project path configuration for Alau Dam Remote Sensing Study (1984-2026).
"""
from pathlib import Path

PROJECT_DIR = Path(
    r"D:\My Documents\MalaGutti Exclusives\MalaGutti's Publications\Alau Remote Sensing Study Codes"
)
DATA_DIR = PROJECT_DIR / "data" if (PROJECT_DIR / "data").exists() else PROJECT_DIR
OUTPUT_DIR = PROJECT_DIR / "outputs"


def resolve_input_file(filename: str) -> Path:
    """Resolve input dataset from configured project path or local fallback."""
    candidates = [
        DATA_DIR / filename,
        PROJECT_DIR / filename,
        Path(__file__).resolve().parent.parent / filename,
        Path.cwd() / filename,
    ]
    for path in candidates:
        if path.exists():
            return path
    raise FileNotFoundError(
        f"Could not find '{filename}' in {PROJECT_DIR} or current working directory."
    )
