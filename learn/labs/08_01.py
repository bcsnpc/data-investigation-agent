"""Read the tool registry and dispatch contracts: delegates to the guarded lab runner."""
from run import main
if __name__ == "__main__":
    import sys
    raise SystemExit(main(["08_01", *sys.argv[1:]]))
