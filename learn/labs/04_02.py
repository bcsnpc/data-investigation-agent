"""Separate live, evaluation-only and replay: delegates to the guarded lab runner."""
from run import main
if __name__ == "__main__":
    import sys
    raise SystemExit(main(["04_02", *sys.argv[1:]]))
