"""Read-only syntax plus object authorization: delegates to the guarded lab runner."""
from run import main
if __name__ == "__main__":
    import sys
    raise SystemExit(main(["13_01", *sys.argv[1:]]))
