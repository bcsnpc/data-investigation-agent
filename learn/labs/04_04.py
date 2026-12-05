"""Keep one execution and account for uncertainty: delegates to the guarded lab runner."""
from run import main
if __name__ == "__main__":
    import sys
    raise SystemExit(main(["04_04", *sys.argv[1:]]))
