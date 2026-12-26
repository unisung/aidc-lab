# AIDC 실무교육 실습 저장소 (공통과정 · 트랙 B)

한림대 AIDC 실무교육 공통과정(AI 데이터센터 구조와 인프라 운영 기초) 실습 파일입니다.
실습 순서와 자세한 설명은 **공통과정 실습가이드**를 따릅니다.

## 받기

```bash
git clone https://github.com/unisung/aidc-lab.git ~/aidc/aidc-lab
cd ~/aidc/aidc-lab
```

수업에서 강사가 버전 태그(예: `v1.0`)를 안내하면 그 버전으로 받습니다.

```bash
git clone --branch v1.0 https://github.com/unisung/aidc-lab.git ~/aidc/aidc-lab
```

## 폴더

| 폴더 | 내용 | 실습 |
|---|---|---|
| `iris-api/` | 붓꽃 분류 FastAPI (Dockerfile, requirements.txt, sample.json) | 공통 L3 |
| `cancer-api/` | 노트북(`notebook/cancer_train.ipynb`)에서 학습 → `model.joblib` → FastAPI → Docker. 유방암 진단 예시 (malignant.json, benign.json). 노트북을 못 쓰면 `python train.py` | 공통 L4 (M8) |
| `k8s/` | deploy.yaml, service.yaml, pvc-demo.yaml, gpu-test.yaml | 공통 L5~L6 |
| `trackb/` | 트랙 B: MLflow·DVC·서빙 API·HPA·LLM 측정·모니터링 | 트랙 B |
| `broken/` | 장애 실습용 YAML (a·b·c) | 공통 L7 |
| `VERSIONS.md` | 수업에서 쓰는 이미지·패키지 버전 | 강사용 |

## 빠른 확인

```bash
cd iris-api
docker build -t iris-api:v1 .
docker run -d --name iris -p 8000:8000 iris-api:v1
curl -X POST localhost:8000/predict -H "Content-Type: application/json" -d @sample.json
```

각자 자기 AWS 서버에서 실습하므로 포트는 예시 그대로 써도 됩니다.

## 주의

- `cancer-api`는 scikit-learn에 포함된 공개·비식별 데이터(Breast Cancer Wisconsin)로 만든 **교육용 예시 모델**입니다. 실제 진단에 사용할 수 없습니다.
- 개인키(`id_ed25519`, `*.pem`), kubeconfig, 암호는 이 저장소나 본인 제출 저장소에 올리지 않습니다.
