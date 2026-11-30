# ===============================================
# Program: 04_test_batches.py
# Author: Jameson Roth
# Date: 2026 11 30
# Description: Test that the resumes in the batches exist in the real dataset.
# ===============================================

from qualtrics.config import DATA_DIR
import polars as pl
import json

r1_pop = (
    pl.read_csv(DATA_DIR / "clean/r1_pop.csv")
    .filter(pl.col.sep_rand == 1, pl.col.hard == 1)
    .select(
        pl.col.index,
        pl.col.age,
        pl.col.totalapprovals,
        pl.col.educ,
        pl.col.sex,
        pl.col.ethnicity,
        pl.col.sth_total_correct,
        pl.col.demo_rand,
    )
)

batch_demo = json.loads(
    pl.read_csv(DATA_DIR / "clean/batched_res_demo.csv")
    .sample(1)
    .select(pl.col.batch)
    .item()
)
batch_no_demo = json.loads(
    pl.read_csv(DATA_DIR / "clean/batched_res_no_demo.csv")
    .sample(1)
    .select(pl.col.batch)
    .item()
)

for i in batch_demo:
    tmp = r1_pop.filter(
        pl.col.demo_rand == 1,
        pl.col.age == i["age"],
        pl.col.totalapprovals == i["totalapprovals"],
        pl.col.educ == i["educ"],
        pl.col.sex == i["sex"],
        pl.col.ethnicity == i["ethnicity"],
        pl.col.sth_total_correct == i["sth_total_correct"],
    )
    if(len(tmp) != 1): print("NO MATCH FOUND.")

for i in batch_no_demo:
    tmp = r1_pop.filter(
        pl.col.demo_rand == 0,
        pl.col.age == i["age"],
        pl.col.totalapprovals == i["totalapprovals"],
        pl.col.educ == i["educ"],
        pl.col.sex == i["sex"],
        pl.col.ethnicity == i["ethnicity"],
        pl.col.sth_total_correct == i["sth_total_correct"],
    )
    if(len(tmp) != 1): print("NO MATCH FOUND.")
