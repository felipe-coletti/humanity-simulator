import sys
from pathlib import Path


# Same import root as main.py.
sys.path.insert(0, str(Path(__file__).resolve().parent.parent / 'src'))
