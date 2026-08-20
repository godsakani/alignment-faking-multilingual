"""Root entry point so imports resolve cleanly: `python run.py [args]`.

Running from the repo root puts it on sys.path, so `config`, `scr`, and `data`
all import as top-level packages.
"""
from scr.main import main

if __name__ == "__main__":
    main()
