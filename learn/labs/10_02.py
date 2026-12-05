"""Separate evaluator judgment from code checks: delegates to the guarded lab runner."""
from run import main
if __name__ == "__main__":
    import sys
    raise SystemExit(main(["10_02", *sys.argv[1:]]))
