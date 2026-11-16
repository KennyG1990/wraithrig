"""Boot the frozen desktop app or its separate Forza input worker."""

import os
from pathlib import Path
import sys
import tempfile

from wraithrig_runtime import open_worker_streams


def main():
    if sys.argv[1:] == ["--forza-worker"]:
        try:
            open_worker_streams()
        except OSError:
            return 3
        from forza_trial import run_worker
        return run_worker()

    with tempfile.TemporaryDirectory(prefix="wraithrig-cache-") as cache:
        os.environ.setdefault("MPLCONFIGDIR", cache)
        if len(sys.argv) == 3 and sys.argv[1] == "--package-smoke":
            try:
                from package_smoke import run
                return run(sys.argv[2])
            except Exception:
                import traceback
                Path(sys.argv[2]).write_text(traceback.format_exc(), encoding="utf-8")
                return 1
        from capture_preview import main as launch
        return launch()


if __name__ == "__main__":
    raise SystemExit(main())
