"""Print the environment report as JSON."""

import json
import sys
from dataclasses import asdict
from pathlib import Path


def main() -> int:
    sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
    from ai_video_studio.utils.environment_checker import EnvironmentChecker

    report = EnvironmentChecker().collect()
    print(json.dumps({**asdict(report), "ready": report.ready}, indent=2))
    return 0 if report.ready else 1


if __name__ == "__main__":
    raise SystemExit(main())
