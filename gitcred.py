#!/usr/bin/env python
# -*- coding: utf-8 -*-
#
# GitHub 자격 증명 조회
# 토큰을 .env 나 원격 URL 에 두지 않고, 윈도우 자격 증명 관리자(Git Credential Manager)에
# 저장된 값을 git credential 로 읽는다. 저장된 값이 없으면 한 번 `git credential-manager github login`
# 으로 로그인한다.
#

import os
import subprocess

CREATE_NO_WINDOW = getattr(subprocess, "CREATE_NO_WINDOW", 0)


def git_env() -> dict[str, str]:
    """git 자식 프로세스 환경. 로그인 창·터미널 질의를 띄우지 않는다(백그라운드 실행이 멈추지 않게)."""
    env = os.environ.copy()
    env["GIT_TERMINAL_PROMPT"] = "0"
    env["GCM_INTERACTIVE"] = "never"
    return env


def github_credential() -> tuple[str, str]:
    """윈도우 자격 증명 관리자의 github.com 자격 증명 (사용자, 토큰). 없거나 실패하면 ("", "")."""
    try:
        result = subprocess.run(
            ["git", "credential", "fill"],
            input="protocol=https\nhost=github.com\n\n",
            capture_output=True,
            text=True,
            encoding="utf-8",
            errors="replace",
            env=git_env(),
            creationflags=CREATE_NO_WINDOW,
            timeout=30,
        )
    except (OSError, subprocess.TimeoutExpired):
        return "", ""
    if result.returncode != 0:
        return "", ""
    values = dict(line.split("=", 1) for line in result.stdout.splitlines() if "=" in line)
    return values.get("username", ""), values.get("password", "")
