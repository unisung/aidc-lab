#!/usr/bin/env bash
# 팀 네임스페이스와 학생별 접속 파일(kubeconfig)을 만든다. 강사 GPU 서버에서 실행.
# 사용: bash make_users.sh 1 kim lee park choi      → team1-kim.yaml ... (토큰 6시간 뒤 만료)
# 학생 권한: 자기 팀 네임스페이스의 Pod 만들기·보기·지우기·로그, 노드 보기(읽기 전용). 그 밖은 불가
set -euo pipefail
TEAM=$1; shift
NS=team$TEAM; HOURS=${HOURS:-6}
export KUBECONFIG=/etc/rancher/k3s/k3s.yaml
PUB=$(curl -s checkip.amazonaws.com)
CA=$(kubectl config view --raw -o jsonpath='{.clusters[0].cluster.certificate-authority-data}')
OUT=~/kubeconfigs; mkdir -p $OUT; chmod 700 $OUT

kubectl apply -f - <<YAML
apiVersion: v1
kind: Namespace
metadata:
  name: $NS
  labels:                                   # 특권 컨테이너·hostPath 같은 위험한 설정 차단
    pod-security.kubernetes.io/enforce: baseline
---
apiVersion: v1
kind: ResourceQuota
metadata: { name: limits, namespace: $NS }
spec:
  hard: { pods: "8", requests.nvidia.com/gpu: "8", limits.cpu: "3", limits.memory: 4Gi }
---
apiVersion: rbac.authorization.k8s.io/v1
kind: Role
metadata: { name: student, namespace: $NS }
rules:
- apiGroups: [""]
  resources: [pods]
  verbs: [get, list, watch, create, delete]
- apiGroups: [""]
  resources: [pods/log, events]
  verbs: [get, list, watch]
---
apiVersion: rbac.authorization.k8s.io/v1
kind: ClusterRole
metadata: { name: node-viewer }
rules:
- apiGroups: [""]
  resources: [nodes]
  verbs: [get, list]
YAML

for NAME in "$@"; do
  SA=$NAME
  kubectl -n $NS create serviceaccount $SA --dry-run=client -o yaml | kubectl apply -f -
  kubectl -n $NS create rolebinding student-$SA --role=student --serviceaccount=$NS:$SA --dry-run=client -o yaml | kubectl apply -f -
  kubectl create clusterrolebinding node-viewer-$NS-$SA --clusterrole=node-viewer --serviceaccount=$NS:$SA --dry-run=client -o yaml | kubectl apply -f -
  TOKEN=$(kubectl -n $NS create token $SA --duration=${HOURS}h)
  F=$OUT/$NS-$NAME.yaml
  cat > $F <<KC
apiVersion: v1
kind: Config
clusters:
- name: gpu-$NS
  cluster: { server: "https://$PUB:6443", certificate-authority-data: $CA }
users:
- name: $NAME
  user: { token: $TOKEN }
contexts:
- name: $NS-$NAME
  context: { cluster: gpu-$NS, user: $NAME, namespace: $NS }
current-context: $NS-$NAME
KC
  chmod 600 $F; echo "만듦: $F (${HOURS}시간 뒤 만료)"
done
echo "학생에게 한 명씩 전달 (클래썸 개별 메시지 등). 화면에 띄우거나 단체방에 올리지 않는다."
echo "수업 뒤 즉시 회수: kubectl delete ns $NS (계정이 지워져 토큰도 무효)"
echo "                 kubectl get clusterrolebinding -o name | grep node-viewer-$NS | xargs kubectl delete ; 이어서 서버 종료"
