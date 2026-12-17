# BaekjoonHub
This is an auto push repository for Baekjoon Online Judge created with [BaekjoonHub](https://github.com/BaekjoonHub/BaekjoonHub).

## 🤖 Gemini 자동 코드 리뷰
풀이가 main에 푸시되면 GitHub Actions(`.github/workflows/gemini-review.yml`)가 새 풀이 파일마다 Gemini 리뷰를 해당 커밋의 코멘트로 남깁니다.

- 필요한 설정: **Settings → Secrets and variables → Actions → Secrets**에 `GEMINI_API_KEY` 추가
- 모델 변경(선택): 같은 화면의 **Variables**에 `GEMINI_MODEL` (예: `gemini-3.6-flash`, 쉼표로 여러 개 지정 시 순서대로 시도)
- API가 429를 돌려주면 2→4→8→…→최대 64초 지수 백오프(서버가 준 대기 시간 우선)로 최대 6번 재시도하고, 그래도 안 되면 다음 모델로 넘어갑니다.
- 다시 리뷰받기: **Actions → Gemini 코드 리뷰 → Run workflow**에 커밋 SHA 입력
