"""Replay recorded turns through the real loop: delegates to the guarded lab runner."""
from run import main
if __name__ == "__main__":
    import sys
    raise SystemExit(main(["05_02", *sys.argv[1:]]))
