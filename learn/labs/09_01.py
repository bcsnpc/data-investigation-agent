"""Create a deterministic evidence reference: delegates to the guarded lab runner."""
from run import main
if __name__ == "__main__":
    import sys
    raise SystemExit(main(["09_01", *sys.argv[1:]]))
