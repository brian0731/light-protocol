"""Allow running via `python -m light_protocol_mvp`."""

from .cli import main

if __name__ == "__main__":
    raise SystemExit(main())
