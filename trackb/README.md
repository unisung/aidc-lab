# 트랙 B 실습 파일 (MLOps 파이프라인·대규모 LLM 모델 서빙)

순서와 설명은 **트랙 B 실습 가이드**를 따릅니다. 데이터는 공개·비식별 유방암 진단 데이터(scikit-learn 내장)이며 교육용입니다. 진단에 사용할 수 없습니다.

| 파일 | 실습 | 어디서 |
|---|---|---|
| `requirements.txt` | B3 Python 환경 | 내 AWS 서버 |
| `train.py`, `train_rf.py`, `register.py` | B4 실험 기록, B6 등록·@champion, 4일차 팀 실험 | 내 AWS 서버 (4일차는 팀 MLflow로) |
| `make_data.py` | B6 DVC 데이터 v1·v2 | 내 AWS 서버 |
| `reg-api/` | B8 @champion 모델 서빙 API | 내 AWS 서버 |
| `k8s/reg-api.yaml`, `hpa.yaml`, `load.yaml` | B10 k3s 배포·HPA·부하 | 내 AWS 서버 |
| `.github/workflows/build.yml` | B11 CI 예시 (선택 과제) | GitHub |
| `gpu/gpu-test.yaml` | B13 GPU Pod 실습 (강사 GPU 서버에 제출) | 실습실 PC |
| `llm/chat.py`, `llm/bench.py` | B14 호출(Traces 기록), B15 측정(MLflow 자동 기록) | 실습실 PC |
| `llm/log_csv.py` | 측정 CSV를 MLflow에 기록 (대체 경로, 4일차 팀 MLflow로 모으기) | 내 AWS 서버 |
| `monitor/` | 4일차 Prometheus·Grafana, 부하 스크립트 | 서빙 담당(D) 서버 |

`<지정 태그>`·`<사설 IP>`·`s000` 같은 자리는 가이드 안내대로 바꿉니다.

**GPU Pod 실습 (3일차 B13):** `gpu/gpu-test.yaml`은 학생용입니다. `gpu/instructor/`의 스크립트는 강사 GPU 서버에서만 실행합니다(k3s·GPU 설정, 팀별 접속 파일 생성).
