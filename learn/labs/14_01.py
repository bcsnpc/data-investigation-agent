"""Keep errors distinct from empty results: delegates to the guarded lab runner."""
from run import main
if __name__ == "__main__":
    import sys
    raise SystemExit(main(["14_01", *sys.argv[1:]]))
