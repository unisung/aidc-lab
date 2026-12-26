#!/usr/bin/env bash
# B18·B20 Docker reg-api(8001)에 부하. 사용: ./load.sh [초, 기본 120]
END=$((SECONDS + ${1:-120}))
while [ $SECONDS -lt $END ]; do
  curl -s -X POST localhost:8001/predict -H "Content-Type: application/json" \
    -d @../reg-api/sample.json > /dev/null
done
echo done
