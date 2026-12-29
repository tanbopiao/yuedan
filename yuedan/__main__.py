"""月旦·评测点评 自检入口：python -m yuedan"""
from yuedan.core import *  # noqa: F401,F403
from yuedan.synthesis import DOMAIN_NAMES  # noqa: F401


def main() -> int:
    assert len(DOMAIN_NAMES) == 6, "六域清单须为六项"
    print("月旦·评测点评 自检通过 —— 月旦品题，臧否有度。")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
