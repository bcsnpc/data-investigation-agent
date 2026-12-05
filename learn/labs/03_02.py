"""Confirm a Teams ticket before starting: delegates to the guarded lab runner."""
from run import main
if __name__ == "__main__":
    import sys
    raise SystemExit(main(["03_02", *sys.argv[1:]]))
