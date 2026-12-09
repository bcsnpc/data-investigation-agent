"""Follow orchestration and hand-offs: delegates to the guarded lab runner."""
from run import main
if __name__ == "__main__":
    import sys
    raise SystemExit(main(["05_01", *sys.argv[1:]]))
