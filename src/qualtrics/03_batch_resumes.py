# ===============================================
# Program: 03_batch_resumes.py
# Author: Jameson Roth
# Date: 2026 11 18
# Description: Put all resumes for r1 participants with sep rand == 1 into random batches of 20 to be evaluated
# ===============================================

from qualtrics.config import DATA_DIR
import polars as pl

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
        pl.col.demo_rand
    )
)

batch_list = []

# Pull random samples of 20 without replacement
def grab_batch(data):
    # take sample of 20 from data
    if len(data) < 20:
        batch_list.append(data.write_json())
        return
    else:
        batch = data.sample(20)
        # store that sample
        batch_list.append(batch.write_json())
        # remove that sample from data
        sampled_indices = batch[["index"]].to_series().to_list()
        data = data.remove(pl.col.index.is_in(sampled_indices))
        # call grab_batch on shortened data
        return grab_batch(data)

grab_batch(r1_pop)

batch_df = pl.DataFrame({"batch": batch_list}).with_row_index()
