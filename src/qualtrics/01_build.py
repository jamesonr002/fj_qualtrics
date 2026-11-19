# ===============================================
# Program: 01_build.py
# Author: Jameson Roth
# Date: 2026 10 29
# Description: Analysis of employee survey 1 data
# ===============================================

import polars as pl
from qualtrics.config import DATA_DIR
import polars.selectors as cs

fn = pl.read_excel(DATA_DIR / "raw/FN_r1_1.xlsx")
fw = pl.read_excel(DATA_DIR / "raw/FW_r1_1.xlsx")
mn = pl.read_excel(DATA_DIR / "raw/MN_r1_1.xlsx")
mw = pl.read_excel(DATA_DIR / "raw/MW_r1_1.xlsx")
# print(mw.columns)
r2_h = pl.read_excel(DATA_DIR / "raw/employee_r2_hard_nosep_1_qualtrics.xlsx")


def clean(data):
    tmp = (
        data.select(
            "completedat",
            "prolific_pid",
            "ft_total_correct",
            "ste_total_correct",
            "sth_total_correct",
            "easy",
            "hard",
            "demo_rand",
            "sep_rand",
            "check1",
            "check2",
            "finished",
            "ethnicitysimplified",
            "sex",
            "age",
            "totalapprovals",
            "highesteducationlevelcompleted",
        )
        .filter(pl.col.finished == 1, pl.col.check1 == 2, pl.col.check2 == 3)
        .with_columns(
            pl.col.ste_total_correct.cast(pl.Int64),
            pl.col.sth_total_correct.cast(pl.Int64),
            pl.col.ft_total_correct.cast(pl.Int64),
        )
        .rename(
            {
                "highesteducationlevelcompleted": "educ",
                "ethnicitysimplified": "ethnicity",
            }
        )
    )
    return tmp


def get_mean_scores(task):
    if task == "first":
        return merged_r1_pop.select(pl.mean("ft_total_correct"))
    if task == "easy":
        return merged_r1_pop.filter(pl.col.easy == "1").select(pl.mean("ste_total_correct"))
    if task == "hard":
        return merged_r1_pop.filter(pl.col.hard == "1").select(pl.mean("sth_total_correct"))


merged_r1_pop = pl.concat([clean(fn), clean(fw), clean(mn), clean(mw)]).with_row_index("index")
merged_r1_pop.write_csv(DATA_DIR / "clean/r1_pop.csv")

r2_h = (
    r2_h.select(pl.all().name.to_lowercase())
    .filter(pl.col.finished == 1)
    .select("prolific_pid", "hard_total_correct")
)
sample_resumes = merged_r1_pop.join(r2_h, on="prolific_pid", how="right")

prob_ids = merged_r1_pop.filter(pl.col.sth_total_correct >= 11)[['prolific_pid']].to_series().to_list()
print(merged_r1_pop.filter(pl.col.prolific_pid.is_in(prob_ids)))
prob_scorers = merged_r1_pop.filter(pl.col.prolific_pid.is_in(prob_ids))
prob_scorers.write_csv(DATA_DIR / "clean/problem_scorers.csv")


sample_resumes.write_csv(DATA_DIR / "clean/sample_resume_pop.csv")
