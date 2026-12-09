"""Reuse only the same target and scope: delegates to the guarded lab runner."""
from run import main
if __name__ == "__main__":
    import sys
    raise SystemExit(main(["09_03", *sys.argv[1:]]))
