"""Read an outcome and run your first assertion: delegates to the guarded lab runner."""
from run import main
if __name__ == "__main__":
    import sys
    raise SystemExit(main(["01_04", *sys.argv[1:]]))
