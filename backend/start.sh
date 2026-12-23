#!/bin/sh
# 배포 서버가 켜질 때 실행한다. 기존 기록은 지우지 않는다.
set -e

python manage.py migrate --noinput
# 공고와 커뮤니티 예시 글은 DB가 비어 있을 때만 넣는다.
if ! python manage.py shell -v 0 -c 'from careers.models import JobPosting; print(JobPosting.objects.exists())' | grep -q True; then
  python manage.py loaddata careers/fixtures/job_postings_alio.json community/fixtures/community_sample.json
fi
# 시연 계정은 없을 때만 만든다. 이미 있으면 그동안의 기록을 그대로 둔다.
# RESET_DEMO_ON_START=true로 다시 켜면 시연 계정만 처음 상태로 되돌린다(되돌린 뒤 꼭 지운다).
if [ "$RESET_DEMO_ON_START" = "true" ]; then
  python manage.py seed_demo
else
  python manage.py seed_demo --if-missing
fi
# 공공데이터 키가 있으면 매일 자정(한국 시간)에 새 공고를 받아 온다.
if [ -n "$DATA_GO_KR_API_KEY" ]; then
  python manage.py sync_job_postings --watch &
fi

exec gunicorn config.wsgi --bind "0.0.0.0:${PORT:-8000}" --workers "${WEB_CONCURRENCY:-2}" --timeout 60
