"""Do not repeat an uncertain model operation: delegates to the guarded lab runner."""
from run import main
if __name__ == "__main__":
    import sys
    raise SystemExit(main(["14_02", *sys.argv[1:]]))
