"""Repair without losing the correct cause: delegates to the guarded lab runner."""
from run import main
if __name__ == "__main__":
    import sys
    raise SystemExit(main(["10_03", *sys.argv[1:]]))
