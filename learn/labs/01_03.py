"""Distinguish a role from a running process: delegates to the guarded lab runner."""
from run import main
if __name__ == "__main__":
    import sys
    raise SystemExit(main(["01_03", *sys.argv[1:]]))
