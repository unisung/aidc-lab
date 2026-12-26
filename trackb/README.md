# 트랙 B 실습 파일 (MLOps 파이프라인·대규모 LLM 모델 서빙)

순서와 설명은 **트랙 B 실습 가이드**를 따릅니다. 데이터는 공개·비식별 유방암 진단 데이터(scikit-learn 내장)이며 교육용입니다. 진단에 사용할 수 없습니다.

| 파일 | 실습 | 어디서 |
|---|---|---|
| `requirements.txt` | B3 Python 환경 | 내 AWS 서버 |
| `train.py`, `register.py` | B4 실험 기록, B6 등록·@champion | 내 AWS 서버 |
| `make_data.py` | B6 DVC 데이터 v1·v2 | 내 AWS 서버 |
| `reg-api/` | B8 @champion 모델 서빙 API | 내 AWS 서버 |
| `k8s/reg-api.yaml`, `hpa.yaml`, `load.yaml` | B10 k3s 배포·HPA·부하 | 내 AWS 서버 |
| `.github/workflows/build.yml` | B11 CI 예시 (선택 과제) | GitHub |
| `llm/chat.py`, `llm/bench.py` | B14 호출, B15 측정 | 실습실 PC |
| `monitor/` | B18 Prometheus·Grafana, 부하 스크립트 | 내 AWS 서버 |

`<지정 태그>`·`<사설 IP>`·`s000` 같은 자리는 가이드 안내대로 바꿉니다.
