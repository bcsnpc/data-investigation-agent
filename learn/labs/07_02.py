"""Preserve numbers and comparison meaning: delegates to the guarded lab runner."""
from run import main
if __name__ == "__main__":
    import sys
    raise SystemExit(main(["07_02", *sys.argv[1:]]))
