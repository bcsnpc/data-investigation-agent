"""Enter through the portal and API: delegates to the guarded lab runner."""
from run import main
if __name__ == "__main__":
    import sys
    raise SystemExit(main(["03_01", *sys.argv[1:]]))
