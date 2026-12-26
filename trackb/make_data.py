"""B6 DVC 실습용 데이터 만들기. 유방암 진단 공개·비식별 데이터 (교육용, 진단 사용 불가)
python make_data.py            -> cancer.csv 569건
python make_data.py --rows 400 -> 앞 400건만 (데이터 v2)
"""
import argparse
from sklearn.datasets import load_breast_cancer

ap = argparse.ArgumentParser()
ap.add_argument("--rows", type=int, default=None)
ap.add_argument("--out", default="cancer.csv")
a = ap.parse_args()
df = load_breast_cancer(as_frame=True).frame
if a.rows:
    df = df.head(a.rows)
df.to_csv(a.out, index=False)
print(f"{a.out}: {len(df)}건")
