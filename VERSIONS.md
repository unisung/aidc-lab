# 버전 고정표

수업 동안 아래 버전만 사용합니다. `latest`처럼 바뀌는 태그는 쓰지 않습니다.
리허설에서 교내 서버와 AWS 서버 양쪽 동작을 확인한 뒤 빈칸을 채우고 `v1.0` 태그를 붙입니다.

## GPU 드라이버 (확인값)

| 환경 | Driver Version | CUDA Version (nvidia-smi 첫 줄) | 확인일 |
|---|---|---|---|
| 교내 GPU 노드 | | | |
| AWS g6.xlarge (aidc-gpu-v1) | | | |

규칙: 컨테이너 이미지의 CUDA 버전 ≤ 두 환경 중 낮은 쪽의 CUDA Version

## 컨테이너 이미지

| 용도 | 이미지:태그 | 비고 |
|---|---|---|
| API 베이스 (iris-api, cancer-api) | python:3.11-slim → 정확한 버전으로 교체 (예: python:3.11.x-slim) | Dockerfile FROM |
| GPU 확인 (L4-4, L7-3) | nvidia/cuda:12.4.1-base-ubuntu22.04 | 교내 CUDA Version이 12.4 이상인지 확인 |
| PyTorch (L4-4) | | 태그에 cuda 버전이 들어간 것 |
| PVC 실습 (L7-2) | busybox → 정확한 버전으로 교체 | |

## Python 패키지

리허설 환경에서 동작 확인 후 아래 명령으로 고정하고 각 폴더의 requirements.txt를 교체합니다.

```bash
docker run --rm iris-api:v1 pip freeze | grep -iE "fastapi|uvicorn|scikit-learn|numpy|scipy|pydantic|starlette|pandas"
```

| 패키지 | 버전 |
|---|---|
| fastapi | |
| uvicorn | |
| scikit-learn | |
| pandas (cancer-api) | |
