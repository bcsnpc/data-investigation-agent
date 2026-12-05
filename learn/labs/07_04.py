"""Treat screenshots as input, not query evidence: delegates to the guarded lab runner."""
from run import main
if __name__ == "__main__":
    import sys
    raise SystemExit(main(["07_04", *sys.argv[1:]]))
