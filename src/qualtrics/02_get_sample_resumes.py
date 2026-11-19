# ===============================================
# Program: 01_get_sample_resumes.py
# Author: Jameson Roth
# Date: 2026 10 22
# Description: Construct JSON sample resumes for loading into employer survey
# ===============================================

from qualtrics.config import DATA_DIR
import polars as pl

sample = pl.read_csv(DATA_DIR / "clean/sample_resume_pop.csv")

sample = (
    sample.filter(pl.col.sep_rand == 0)
    .with_columns(
        (pl.col.sth_total_correct).alias("r1_score"),
        (pl.col.hard_total_correct).alias("r2_score"),
    )
)

print(len(sample))

sample_50 = (
    sample.sample(50)
    .select("totalapprovals", "ethnicity", "educ", "sex", "age", "r1_score", "r2_score")
    .with_row_index()
)
print(sample_50)

sample_50_json = sample_50.write_ndjson(DATA_DIR / "clean/sample_resumes.json")
