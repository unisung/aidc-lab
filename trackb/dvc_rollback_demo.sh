#!/usr/bin/env bash
# DVC 데이터 버전 되돌리기 시연: v1 → v2 → v1
#   - 파일만 되돌리기(HEAD 그대로) 와 커밋으로 남기기, HEAD 이동(detached) 을 차례로 보여 줌
# 사용: source ~/mlops/bin/activate
#       bash ~/aidc/aidc-lab/trackb/dvc_rollback_demo.sh        (단계마다 Enter, 연습 폴더 ~/dvc-rollback)
#       NOPAUSE=1 bash ...                                      (멈추지 않고 끝까지)
set -e
HERE=$(cd "$(dirname "$0")" && pwd)
DEMO=~/dvc-rollback
command -v dvc >/dev/null || { echo "dvc가 없습니다. source ~/mlops/bin/activate 후 다시 실행하세요."; exit 1; }

B=$'\e[1;36m'; Y=$'\e[1;33m'; N=$'\e[0m'
step() { echo; echo "${B}━━━ $1 ━━━${N}"; }
run()  { echo "${Y}\$ $*${N}"; eval "$@"; }
pause() { [ -n "$NOPAUSE" ] || [ ! -t 0 ] || read -r -p "  (Enter: 다음 단계) " _; }
rows()  { echo "  → cancer.csv 줄 수: $(wc -l < cancer.csv) (헤더 1줄 포함)"; }

step "0. 연습 폴더 새로 만들기 ($DEMO)"
rm -rf "$DEMO" && mkdir -p "$DEMO" && cd "$DEMO"
run "git init -q && dvc init -q"
git config user.name  >/dev/null || git config user.name  "aidc-student"
git config user.email >/dev/null || git config user.email "student@example.com"
run "git commit -qm 'dvc init' && git log --oneline --decorate"
pause

step "1. 데이터 v1 (569건) 기록"
run "python $HERE/make_data.py"
run "dvc add -q cancer.csv"
run "git add cancer.csv.dvc .gitignore && git commit -qm 'data v1'"
run "grep -- '- md5' cancer.csv.dvc"; rows
run "git log --oneline --decorate"
pause

step "2. 데이터 v2 (400건) 기록"
run "python $HERE/make_data.py --rows 400"
run "dvc add -q cancer.csv"
run "git commit -qam 'data v2'"
run "grep -- '- md5' cancer.csv.dvc"; rows
run "git log --oneline --decorate"
echo "  → md5가 v1과 다름 = 데이터 버전이 바뀜"
pause

step "3. 파일만 v1으로 되돌리기 (HEAD는 그대로)"
run "git checkout HEAD~1 -- cancer.csv.dvc"
run "dvc checkout -q cancer.csv.dvc"; rows
run "git log --oneline --decorate"
echo "  → HEAD는 여전히 data v2. 파일 내용만 v1 (아래 status에 modified)"
run "git status --short"
pause

step "4. 되돌린 것을 커밋으로 남기기 (실무 방식)"
run "git commit -qm 'data v1로 되돌림'"
run "git log --oneline --decorate"; rows
echo "  → 기록: dvc init → v1 → v2 → v1로 되돌림. 언제 왜 되돌렸는지 남음"
pause

step "5. (참고) HEAD 자체를 옮겨 과거 구경하기: detached HEAD"
run "git switch -q --detach HEAD~1"
run "dvc checkout -q cancer.csv.dvc"; rows
run "git log --oneline --decorate --all"
echo "  → HEAD가 data v2 커밋으로 이동 (구경만, 여기서 커밋하지 않음)"
pause
run "git switch -q -"
run "dvc checkout -q cancer.csv.dvc"; rows
run "git log --oneline --decorate"
echo "  → 원래 브랜치의 최신(data v1로 되돌림)으로 복귀"

step "끝"
echo "정리하려면: rm -rf $DEMO"
