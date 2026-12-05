"""Read dependencies instead of guessing links: delegates to the guarded lab runner."""
from run import main
if __name__ == "__main__":
    import sys
    raise SystemExit(main(["11_02", *sys.argv[1:]]))
