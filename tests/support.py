import os
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

# Draw without opening a window.
os.environ["SDL_VIDEODRIVER"] = "dummy"
