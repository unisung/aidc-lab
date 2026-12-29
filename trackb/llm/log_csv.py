"""bench.py가 만든 CSV를 MLflow 실험 "llm-bench"에 기록한다.
쓰는 곳 ① 3일차: 실습실 PC에 MLflow를 못 깔았을 때 → CSV를 내 서버로 올려 내 서버에서 기록
  PS> scp -i $k bench_*.csv ubuntu@$ip:~/mlops-work/
  $ cd ~/mlops-work && python ~/aidc/aidc-lab/trackb/llm/log_csv.py bench_*.csv
쓰는 곳 ② 4일차 팀: 각자 CSV를 팀 MLflow(A 서버)로 모은다
  $ MLFLOW_TRACKING_URI=http://<A 서버 IP>:5000 python log_csv.py --who <이름> bench_*.csv"""
import argparse, csv, os
import mlflow

ap = argparse.ArgumentParser()
ap.add_argument("files", nargs="+")
ap.add_argument("--who", default="", help="측정한 사람 (팀 MLflow에서 구분용)")
a = ap.parse_args()
mlflow.set_tracking_uri(os.getenv("MLFLOW_TRACKING_URI", "http://localhost:5000"))
mlflow.set_experiment("llm-bench")
for path in a.files:
    rows = list(csv.DictReader(open(path, encoding="utf-8")))
    m = rows[0]
    name = f"{m['engine']}-{m['model']}" + (f" ({a.who})" if a.who else "")
    with mlflow.start_run(run_name=name):
        mlflow.log_params({k: m[k] for k in ("engine", "model", "quant", "gpu")})
        if a.who:
            mlflow.set_tag("who", a.who)
        for r in rows:
            c = int(r["concurrency"])
            if r["ttft_s"] != "nan":
                mlflow.log_metric("ttft_s", float(r["ttft_s"]), step=c)
            mlflow.log_metric("tok_s", float(r["tok_s"]), step=c)
        mlflow.log_artifact(path)
    print("기록:", path, "→", name)
