"""Render a saved result for Teams and ServiceNow: delegates to the guarded lab runner."""
from run import main
if __name__ == "__main__":
    import sys
    raise SystemExit(main(["17_02", *sys.argv[1:]]))
