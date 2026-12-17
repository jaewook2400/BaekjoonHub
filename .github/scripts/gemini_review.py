#!/usr/bin/env python3
"""BaekjoonHub로 올라온 풀이를 Gemini로 리뷰해 커밋 코멘트로 남긴다.

환경 변수
  GEMINI_API_KEY   (필수) Google AI Studio에서 발급한 키
  GEMINI_MODEL     (선택) 사용할 모델. 비우면 DEFAULT_MODELS를 순서대로 시도
  GITHUB_TOKEN     (필수) Actions가 넣어 주는 토큰
  GITHUB_REPOSITORY, GITHUB_EVENT_PATH, GITHUB_SHA  Actions가 자동 설정
  INPUT_SHA        (선택) 수동 실행 시 리뷰할 커밋
  DRY_RUN=1        (선택) API 호출 없이 프롬프트만 출력 (로컬 테스트용)

표준 라이브러리만 사용한다.
"""

from __future__ import annotations

import html
import http.client
import json
import os
import random
import re
import subprocess
import sys
import time
import urllib.error
import urllib.request

# 위에서부터 차례로 시도. 모델이 없어졌거나(404) 끝까지 429면 다음 모델로 넘어간다.
DEFAULT_MODELS = ["gemini-3.8-flash", "gemini-3.6-flash", "gemini-3.5-flash-lite"]

CODE_EXTENSIONS = {
    ".py", ".c", ".cc", ".cpp", ".cxx", ".h", ".hpp", ".java", ".kt", ".kts",
    ".js", ".mjs", ".ts", ".go", ".rs", ".rb", ".swift", ".cs", ".scala",
    ".php", ".lua", ".pl", ".r", ".dart", ".sql", ".sh",
}

# ── 지수 백오프 설정 ────────────────────────────────────────────
MAX_RETRIES = 6          # 재시도 횟수 (첫 요청 제외)
BACKOFF_BASE = 2.0       # 첫 대기 시간(초). 2, 4, 8, 16, 32, 64 ...
BACKOFF_MAX = 64.0       # 한 번에 기다리는 최대 시간(초)
RETRY_STATUSES = {429, 500, 502, 503, 504}

MAX_PROBLEM_CHARS = 6000
MAX_CODE_CHARS = 20000

SYSTEM_PROMPT = """너는 알고리즘 문제 풀이를 리뷰하는 친절하지만 날카로운 코드 리뷰어다.
리뷰 대상은 백준(BOJ) 등 온라인 저지에서 이미 '맞았습니다'를 받은 풀이다.
정답 여부보다 실력 향상에 도움이 되는 피드백에 집중한다.

아래 형식의 한국어 마크다운으로, 군더더기 없이 작성한다.

### 요약
한두 문장으로 풀이 접근을 정리.

### 복잡도
시간·공간 복잡도(빅오)와 입력 제한 대비 여유가 있는지.

### 개선할 점
- 가독성, 변수 이름, 내장 함수 이름 가리기(sum, str, list 등), 불필요한 연산,
  입출력 속도(예: 파이썬 sys.stdin.readline) 등 구체적인 지적을 줄 단위로.
- 통과는 했지만 깨질 수 있는 엣지 케이스나 반례가 있으면 꼭 언급.
- 지적할 것이 없으면 "특별히 없음"이라고 적는다.

### 다른 풀이
더 간결하거나 효율적인 방법이 있으면 짧은 코드와 함께 제시. 없으면 생략.

### 한 줄 평
"""


def log(msg: str) -> None:
    print(msg, flush=True)


def git(*args: str) -> bytes:
    return subprocess.run(
        ["git", "-c", "core.quotepath=false", *args],
        check=True, capture_output=True,
    ).stdout


def git_show(sha: str, path: str) -> str | None:
    try:
        return git("show", f"{sha}:{path}").decode("utf-8", errors="replace")
    except subprocess.CalledProcessError:
        return None


# ── HTTP + 지수 백오프 ─────────────────────────────────────────
class HttpError(Exception):
    def __init__(self, status: int, body: str):
        super().__init__(f"HTTP {status}: {body[:500]}")
        self.status = status
        self.body = body


def _retry_after_seconds(err: urllib.error.HTTPError, body: str) -> float | None:
    """서버가 알려 준 대기 시간이 있으면 그 값을 쓴다."""
    header = err.headers.get("Retry-After") if err.headers else None
    if header:
        try:
            return float(header)
        except ValueError:
            pass
    # Gemini는 429 응답 본문의 RetryInfo에 "retryDelay": "23s" 형식으로 알려 준다.
    m = re.search(r'"retryDelay"\s*:\s*"([\d.]+)s"', body)
    if m:
        return float(m.group(1))
    return None


def request_with_backoff(url: str, *, data: dict | None, headers: dict, label: str) -> dict:
    """429/5xx면 지수 백오프(+지터)로 재시도. 다른 오류나 재시도 소진 시 HttpError."""
    payload = json.dumps(data).encode() if data is not None else None
    for attempt in range(MAX_RETRIES + 1):
        req = urllib.request.Request(
            url, data=payload, headers=headers,
            method="POST" if payload is not None else "GET",
        )
        try:
            with urllib.request.urlopen(req, timeout=120) as resp:
                return json.loads(resp.read().decode() or "{}")
        except urllib.error.HTTPError as e:
            body = e.read().decode(errors="replace")
            if e.code not in RETRY_STATUSES or attempt == MAX_RETRIES:
                raise HttpError(e.code, body) from None
            hinted = _retry_after_seconds(e, body)
            backoff = min(BACKOFF_MAX, BACKOFF_BASE * (2 ** attempt))
            wait = max(backoff, hinted or 0) + random.uniform(0, 1)
            log(f"  [{label}] HTTP {e.code} → {wait:.1f}초 후 재시도 "
                f"({attempt + 1}/{MAX_RETRIES})")
            time.sleep(wait)
        # 연결이 응답 없이 끊김(RemoteDisconnected), 리셋, 타임아웃 등.
        # RemoteDisconnected는 URLError가 아니라서 OSError/HTTPException으로 잡아야 한다.
        except (OSError, http.client.HTTPException) as e:
            if attempt == MAX_RETRIES:
                raise
            wait = min(BACKOFF_MAX, BACKOFF_BASE * (2 ** attempt)) + random.uniform(0, 1)
            log(f"  [{label}] 네트워크 오류({type(e).__name__}: {e}) → {wait:.1f}초 후 재시도 "
                f"({attempt + 1}/{MAX_RETRIES})")
            time.sleep(wait)
    raise RuntimeError("unreachable")


# ── Gemini ────────────────────────────────────────────────────
def call_gemini(prompt: str, api_key: str, models: list[str]) -> tuple[str, str]:
    body = {
        "systemInstruction": {"parts": [{"text": SYSTEM_PROMPT}]},
        "contents": [{"role": "user", "parts": [{"text": prompt}]}],
    }
    last_err: Exception | None = None
    for model in models:
        url = f"https://generativelanguage.googleapis.com/v1beta/models/{model}:generateContent"
        try:
            res = request_with_backoff(
                url, data=body, label=model,
                headers={"Content-Type": "application/json", "x-goog-api-key": api_key},
            )
        except HttpError as e:
            last_err = e
            # 모델이 없거나(404/400) 백오프를 다 써도 429면 다음 모델로
            if e.status in (400, 404) or e.status in RETRY_STATUSES:
                log(f"  {model} 사용 불가 (HTTP {e.status}), 다음 모델 시도")
                continue
            raise
        except (OSError, http.client.HTTPException) as e:
            # 백오프를 다 써도 연결이 계속 끊기면 다음 모델로
            last_err = e
            log(f"  {model} 연결 실패 ({type(e).__name__}), 다음 모델 시도")
            continue
        parts = (res.get("candidates") or [{}])[0].get("content", {}).get("parts", [])
        text = "".join(p.get("text", "") for p in parts if not p.get("thought"))
        if text.strip():
            return text.strip(), model
        last_err = RuntimeError(f"{model}: 빈 응답 {json.dumps(res)[:300]}")
        log(f"  {last_err}")
    raise RuntimeError(f"모든 모델 실패: {last_err}")


# ── GitHub ────────────────────────────────────────────────────
def post_commit_comment(repo: str, sha: str, body: str, token: str) -> str:
    res = request_with_backoff(
        f"https://api.github.com/repos/{repo}/commits/{sha}/comments",
        data={"body": body}, label="GitHub",
        headers={
            "Authorization": f"Bearer {token}",
            "Accept": "application/vnd.github+json",
            "X-GitHub-Api-Version": "2022-11-28",
            "Content-Type": "application/json",
        },
    )
    return res.get("html_url", "")


# ── 리뷰 대상 찾기 ─────────────────────────────────────────────
def target_commits() -> list[str]:
    if os.environ.get("INPUT_SHA"):
        return [git("rev-parse", os.environ["INPUT_SHA"]).decode().strip()]
    event_path = os.environ.get("GITHUB_EVENT_PATH")
    if event_path and os.path.exists(event_path):
        with open(event_path, encoding="utf-8") as f:
            event = json.load(f)
        ids = [c["id"] for c in event.get("commits", []) if c.get("id")]
        if ids:
            return ids
    return [os.environ.get("GITHUB_SHA") or git("rev-parse", "HEAD").decode().strip()]


def changed_code_files(sha: str) -> list[str]:
    out = git("diff-tree", "--no-commit-id", "--name-only", "-r", "--root",
              "--diff-filter=AM", "-z", sha)
    paths = [p for p in out.decode("utf-8").split("\0") if p]
    return [
        p for p in paths
        if not p.startswith(".github/")
        and os.path.splitext(p)[1].lower() in CODE_EXTENSIONS
    ]


def clean_problem(readme: str) -> str:
    text = re.sub(r"<br\s*/?>|</p>|</tr>|</li>", "\n", readme)
    text = re.sub(r"<[^>]+>", " ", text)
    text = html.unescape(text)
    text = re.sub(r"[ \t\u00a0]+", " ", text)
    text = re.sub(r"\n\s*\n+", "\n\n", text).strip()
    return text[:MAX_PROBLEM_CHARS]


def build_prompt(sha: str, path: str, code: str) -> str:
    folder = os.path.dirname(path)
    readme = git_show(sha, f"{folder}/README.md" if folder else "README.md")
    message = git("log", "-1", "--format=%B", sha).decode("utf-8", errors="replace").strip()
    lang = os.path.splitext(path)[1].lstrip(".")
    problem = clean_problem(readme) if readme else "(문제 설명 없음)"
    return (
        f"## 커밋 메시지\n{message}\n\n"
        f"## 문제\n{problem}\n\n"
        f"## 제출 코드 ({os.path.basename(path)})\n```{lang}\n{code[:MAX_CODE_CHARS]}\n```"
    )


def main() -> int:
    dry_run = os.environ.get("DRY_RUN") == "1"
    api_key = os.environ.get("GEMINI_API_KEY", "")
    token = os.environ.get("GITHUB_TOKEN", "")
    repo = os.environ.get("GITHUB_REPOSITORY", "")
    models = [m.strip() for m in os.environ.get("GEMINI_MODEL", "").split(",") if m.strip()]
    models = models or DEFAULT_MODELS

    if not dry_run and not api_key:
        log("::error::GEMINI_API_KEY 시크릿이 없습니다. "
            "Settings → Secrets and variables → Actions에서 추가하세요.")
        return 1

    summary: list[str] = []
    failures = 0
    for sha in target_commits():
        files = changed_code_files(sha)
        if not files:
            log(f"{sha[:7]}: 리뷰할 코드 파일 없음")
            continue
        for path in files:
            code = git_show(sha, path)
            if not code or not code.strip():
                continue
            log(f"{sha[:7]}: {path} 리뷰 중")
            prompt = build_prompt(sha, path, code)
            if dry_run:
                log("----- PROMPT -----\n" + prompt + "\n------------------")
                continue
            try:
                review, model = call_gemini(prompt, api_key, models)
                comment = (f"## 🤖 Gemini 코드 리뷰 — `{os.path.basename(path)}`\n\n"
                           f"{review}\n\n---\n<sub>{model} 자동 리뷰 · "
                           f"틀린 내용이 있을 수 있어요</sub>")
                url = post_commit_comment(repo, sha, comment, token)
                log(f"  코멘트 작성 완료: {url}")
                summary.append(f"- ✅ `{path}` → [{sha[:7]}]({url})")
            except Exception as e:  # 한 파일 실패가 나머지를 막지 않게
                failures += 1
                log(f"::error::{path} 리뷰 실패: {e}")
                summary.append(f"- ❌ `{path}`: {e}")

    step_summary = os.environ.get("GITHUB_STEP_SUMMARY")
    if step_summary and summary:
        with open(step_summary, "a", encoding="utf-8") as f:
            f.write("## Gemini 코드 리뷰\n" + "\n".join(summary) + "\n")
    return 1 if failures else 0


if __name__ == "__main__":
    sys.exit(main())
