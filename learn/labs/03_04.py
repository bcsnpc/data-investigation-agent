"""Return an answer without resolving the incident blindly: delegates to the guarded lab runner."""
from run import main
if __name__ == "__main__":
    import sys
    raise SystemExit(main(["03_04", *sys.argv[1:]]))
