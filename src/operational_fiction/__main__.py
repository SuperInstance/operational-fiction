"""Allow ``python -m operational_fiction``."""

import sys

from operational_fiction.cli import main

if __name__ == "__main__":
    sys.exit(main())
