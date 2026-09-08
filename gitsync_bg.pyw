#!/usr/bin/env pythonw
# -*- coding: utf-8 -*-
#
# gitsync 백그라운드 실행 런처
#
# 콘솔(cmd) 창을 전혀 띄우지 않고 gitsync.py 를 실행한다.
# 확장자가 .pyw 이므로 탐색기에서 더블클릭하면 pythonw.exe 가 창 없이 실행하며,
# 명령줄에서는 아래처럼 실행한다.
#
# 사용법:
#     pythonw gitsync_bg.pyw            # 모든 구독 저장소 동기화(창 없음)
#     pythonw gitsync_bg.pyw --list     # gitsync.py 인자를 그대로 전달
#
# 진행 상황/오류는 화면 대신 data/gitsync_bg.log 에 UTF-8로 기록된다.

import runpy
import sys
import traceback
from datetime import datetime
from pathlib import Path

SCRIPT_DIR = Path(__file__).parent  # 이 런처가 있는 폴더(프로젝트 루트)
TARGET_SCRIPT = SCRIPT_DIR / "gitsync.py"  # 실제로 실행할 동기화 스크립트
LOG_FILE = SCRIPT_DIR / "data" / "gitsync_bg.log"  # 실행 로그(매 실행 시 새로 씀)


# 반환값: 프로세스 종료 코드 (정상 0, 예외 발생 1, gitsync가 지정한 코드 우선)
def run_gitsync(argv: list[str]) -> int:
    """gitsync.py 를 현재 프로세스에서 실행하고 종료 코드를 반환한다.

    별도 프로세스를 띄우지 않으므로 콘솔 창이 생기지 않는다.

    Args:
        argv: gitsync.py 에 전달할 인자 목록(스크립트명 제외).

    Returns:
        int: gitsync.py 의 종료 코드. 예외로 중단되면 1.
    """
    sys.argv = [str(TARGET_SCRIPT)] + argv  # argparse가 읽을 인자 재구성
    try:
        runpy.run_path(str(TARGET_SCRIPT), run_name="__main__")
    except SystemExit as e:
        return int(e.code) if isinstance(e.code, int) else 0
    except Exception:
        traceback.print_exc()
        return 1
    return 0


# 반환값: 없음 (종료 코드는 sys.exit로 반환)
def main() -> None:
    """로그 파일로 출력을 돌린 뒤 gitsync.py 를 실행한다."""
    LOG_FILE.parent.mkdir(parents=True, exist_ok=True)

    with open(LOG_FILE, "w", encoding="utf-8", errors="replace") as log:
        log.reconfigure(line_buffering=True)  # 실행 중에도 로그를 바로 확인 가능
        sys.stdout = log  # pythonw에서는 원래 stdout이 None이므로 반드시 교체
        sys.stderr = log

        started_at = datetime.now()  # 시작 시각(로그 머리말용)
        print(f"=== gitsync 백그라운드 시작: {started_at:%Y-%m-%d %H:%M:%S} ===")

        exit_code = run_gitsync(sys.argv[1:])

        elapsed = (datetime.now() - started_at).total_seconds()  # 총 소요 시간(초)
        print(f"=== 종료 코드 {exit_code} / 소요 {elapsed:.1f}초 ===")

    sys.exit(exit_code)


if __name__ == "__main__":
    main()
