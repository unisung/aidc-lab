# 버전 고정표

수업 동안 아래 버전만 사용합니다. `latest`처럼 바뀌는 태그는 쓰지 않습니다.
리허설에서 교내 서버와 AWS 서버 양쪽 동작을 확인한 뒤 빈칸을 채우고 `v1.0` 태그를 붙입니다.

## GPU 드라이버 (확인값)

| 환경 | Driver Version | CUDA Version (nvidia-smi 첫 줄) | 확인일 |
|---|---|---|---|
| 교내 GPU 노드 | (확인 필요) | (확인 필요, 12.4 이상이어야 함) | |
| AWS g6.xlarge (Deep Learning Base AMI with Single CUDA, Ubuntu 24.04) | 620.70.10 | 13.5 | 2026-12-21 |

규칙: 컨테이너 이미지의 CUDA 버전 ≤ 두 환경 중 낮은 쪽의 CUDA Version

참고: 최신 드라이버의 `nvidia-smi`는 첫 줄이 `KMD Version`(=드라이버)·`CUDA UMD Version`(=CUDA)으로, 이전 드라이버는 `Driver Version`·`CUDA Version`으로 나옵니다. 뜻은 같습니다.

## 컨테이너 이미지

| 용도 | 이미지:태그 | 비고 |
|---|---|---|
| API 베이스 (iris-api, cancer-api) | python:3.11.18-slim@sha256:d53230baf257e695b3d3096b8bfe47bb24ebde171eb74b9d3c5164cf017849cf | Dockerfile FROM. sha256으로 고정해 태그가 바뀌어도 같은 이미지 |
| GPU 확인 (L4-4, L7-3) | nvidia/cuda:12.4.1-base-ubuntu22.04 | AWS 동작 확인(2026-12-21). 교내 CUDA Version이 12.4 이상인지 확인 |
| PyTorch (L4-4) | | 태그에 cuda 버전이 들어간 것 |
| PVC 실습 (L7-2) | busybox → 정확한 버전으로 교체 | |

## Python 패키지

리허설 환경에서 동작 확인 후 아래 명령으로 고정하고 각 폴더의 requirements.txt를 교체합니다.

```bash
docker run --rm iris-api:v1 pip freeze | grep -iE "fastapi|uvicorn|scikit-learn|numpy|scipy|pydantic|starlette|pandas"
```

| 패키지 | 버전 |
|---|---|
| fastapi | 0.168.3 |
| starlette | 1.11.2 |
| pydantic | 2.14.4 |
| uvicorn | 0.58.0 |
| scikit-learn | 1.9.1 |
| numpy | 2.4.6 |
| scipy | 1.17.1 |
| pandas (cancer-api) | 3.1.2 |

## 리허설 기록

| 날짜 | 환경 | 확인 내용 | 결과 |
|---|---|---|---|
| 2026-12-21 | AWS g6.xlarge | CUDA 12.4 컨테이너에서 NVIDIA L4 인식 | 통과 |
| 2026-12-21 | AWS g6.xlarge | iris-api 빌드(31초)·/predict setosa 0.9816 | 통과 |
| 2026-12-21 | AWS g6.xlarge | cancer-api 빌드(35초)·malignant 1.0 / benign 0.0705 | 통과 |
| | AWS g6.xlarge | k3s L5~L8, broken-a/b/c | |
| | 교내 | L1~L8 학생 권한 | |
