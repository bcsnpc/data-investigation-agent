"""Separate missing capture from zero activity: delegates to the guarded lab runner."""
from run import main
if __name__ == "__main__":
    import sys
    raise SystemExit(main(["15_04", *sys.argv[1:]]))
