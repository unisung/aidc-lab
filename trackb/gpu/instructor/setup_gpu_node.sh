#!/usr/bin/env bash
# 강사 GPU 서버(g6.xlarge, DLAMI Ubuntu) 1대를 GPU Pod 실습용 k3s 노드로 만든다.
# 사용: bash setup_gpu_node.sh            (서버를 켠 당일, 탄력적 IP를 붙였다면 붙인 뒤에)
# 보안그룹: 22(강사 IP), 6443(강의실 IP /32)만. 0.0.0.0/0 금지
set -euo pipefail
K3S_VERSION=v1.37.4+k3s1
DIR=$(cd "$(dirname "$0")" && pwd)
PUB=$(curl -s checkip.amazonaws.com)
echo "== 공인 IP: $PUB"

echo "== 1. 드라이버·컨테이너 툴킷 확인 (DLAMI에 들어 있음)"
nvidia-smi -L
command -v nvidia-container-runtime >/dev/null || { echo "nvidia-container-toolkit이 없습니다. DLAMI(Base OSS Nvidia Driver GPU AMI)로 다시 만드세요."; exit 1; }

echo "== 2. k3s 설치 (공인 IP를 인증서에 넣어 학생 PC에서 접속 가능하게)"
curl -sfL https://get.k3s.io | INSTALL_K3S_VERSION=$K3S_VERSION sh -s - \
  --write-kubeconfig-mode 644 --tls-san "$PUB"
export KUBECONFIG=/etc/rancher/k3s/k3s.yaml
until kubectl get nodes 2>/dev/null | grep -q " Ready"; do sleep 3; done
kubectl get nodes

echo "== 3. k3s가 nvidia 런타임을 찾았는지"
sudo grep -rl nvidia /var/lib/rancher/k3s/agent/etc/containerd/ || { echo "containerd 설정에 nvidia가 없습니다. sudo systemctl restart k3s 후 다시 확인"; exit 1; }

echo "== 4. RuntimeClass + device plugin"
kubectl apply -f "$DIR/device-plugin.yaml"
kubectl -n kube-system rollout status ds/nvidia-device-plugin-daemonset --timeout=180s
for i in $(seq 1 30); do
  G=$(kubectl get node -o jsonpath='{.items[0].status.allocatable.nvidia\.com/gpu}' 2>/dev/null || true)
  [ -n "$G" ] && break; sleep 4
done
echo "노드의 nvidia.com/gpu = ${G:-없음}"
[ "${G:-0}" -ge 1 ] || { echo "GPU가 노드에 보이지 않습니다: kubectl -n kube-system logs ds/nvidia-device-plugin-daemonset"; exit 1; }

echo "== 5. 실습 이미지 미리 받기 (학생 16명이 동시에 받지 않게)"
sudo k3s ctr images pull docker.io/nvidia/cuda:12.4.1-base-ubuntu22.04 >/dev/null

echo "== 6. 강사 확인용 GPU Pod"
sed 's/gpu-NAME/gpu-instructor/' "$DIR/../gpu-test.yaml" | kubectl apply -f -
kubectl wait --for=jsonpath='{.status.phase}'=Running pod/gpu-instructor --timeout=120s
sleep 3; kubectl logs gpu-instructor | head -12
kubectl delete pod gpu-instructor --wait=false
echo "== 완료. 다음: bash make_users.sh <팀번호> <이름1> <이름2> <이름3> <이름4>"
