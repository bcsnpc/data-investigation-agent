"""Keep grading outside the demo loop: delegates to the guarded lab runner."""
from run import main
if __name__ == "__main__":
    import sys
    raise SystemExit(main(["17_01", *sys.argv[1:]]))
