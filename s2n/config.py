from pathlib import Path
import os
ROOT = Path(__file__).resolve().parent.parent
DATA = Path(os.getenv("S2N_DATA", ROOT / "data"))
try:
    from dotenv import load_dotenv
    load_dotenv(ROOT / ".env")
except Exception:
    pass
