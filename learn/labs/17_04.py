"""Plan read-only Azure checks and explicit live work: delegates to the guarded lab runner."""
from run import main
if __name__ == "__main__":
    import sys
    raise SystemExit(main(["17_04", *sys.argv[1:]]))
