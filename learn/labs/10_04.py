"""Bound repair attempts and keep a handoff: delegates to the guarded lab runner."""
from run import main
if __name__ == "__main__":
    import sys
    raise SystemExit(main(["10_04", *sys.argv[1:]]))
