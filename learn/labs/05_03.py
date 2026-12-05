"""Pause for a missing user fact: delegates to the guarded lab runner."""
from run import main
if __name__ == "__main__":
    import sys
    raise SystemExit(main(["05_03", *sys.argv[1:]]))
