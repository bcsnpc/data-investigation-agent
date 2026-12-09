"""Resume the same case, not a new ticket: delegates to the guarded lab runner."""
from run import main
if __name__ == "__main__":
    import sys
    raise SystemExit(main(["05_04", *sys.argv[1:]]))
