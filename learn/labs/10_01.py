"""Pass and fail the delivery contract: delegates to the guarded lab runner."""
from run import main
if __name__ == "__main__":
    import sys
    raise SystemExit(main(["10_01", *sys.argv[1:]]))
