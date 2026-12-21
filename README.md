# AIDC 공통과정 실습 저장소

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
| `iris-api/` | 붓꽃 분류 FastAPI (Dockerfile, requirements.txt, sample.json) | L4 |
| `cancer-api/` | 유방암 진단 예시 API (malignant.json, benign.json) | L4-5 응용 |
| `k8s/` | deploy.yaml, service.yaml, pvc-demo.yaml, gpu-test.yaml | L6~L8 |
| `broken/` | 장애 실습용 YAML (강사가 하나씩 배정) | L8-2 |
| `VERSIONS.md` | 수업에서 쓰는 이미지·패키지 버전 | 강사용 |

## 빠른 확인

```bash
cd iris-api
docker build -t iris-api:v1 .
docker run -d --name iris-<학번> -p <내 포트>:8000 iris-api:v1
curl -X POST localhost:<내 포트>/predict -H "Content-Type: application/json" -d @sample.json
```

포트·네임스페이스는 강사가 배정한 값을 씁니다. 공용 서버에서 다른 사람 포트를 쓰면 충돌합니다.

## 주의

- `cancer-api`는 scikit-learn에 포함된 공개·비식별 데이터(Breast Cancer Wisconsin)로 만든 **교육용 예시 모델**입니다. 실제 진단에 사용할 수 없습니다.
- 개인키(`id_ed25519`, `*.pem`), kubeconfig, 암호는 이 저장소나 본인 제출 저장소에 올리지 않습니다.
