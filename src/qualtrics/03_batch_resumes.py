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
        pl.col.demo_rand,
    )
)

print(len(r1_pop))
r1_demo = r1_pop.filter(pl.col.demo_rand == 1)
r1_no_demo = r1_pop.filter(pl.col.demo_rand == 0)
print(len(r1_no_demo))
print(len(r1_demo))


# Pull random samples of 20 without replacement
def grab_batch(data):
    # take sample of 20 from data
    sampled_indices = []
    if len(data) < 20:
        if len(data) == 0:
            return batch_list
        else:
            print(len(data))
            indices = data[["index"]].to_series().to_list()
            # I know that the no demo one is the only one not divisible by 20 (n = 318)
            r1_no_demo_add = r1_no_demo.remove(pl.col.index.is_in(indices))
            print("ADDING:")
            print(r1_no_demo_add)
            add = r1_no_demo_add.sample(2)
            data = pl.concat([data, add])
            print(len(data))
            batch_list.append(data.write_json())
            return batch_list
    else:
        batch = data.sample(20)
        # store that sample
        batch_list.append(batch.write_json())
        # remove that sample from data
        sampled_indices = batch[["index"]].to_series().to_list()
        data = data.remove(pl.col.index.is_in(sampled_indices))
        # call grab_batch on shortened data
        return grab_batch(data)


batch_list = []
demo_batches = grab_batch(r1_demo)
batch_list = []
no_demo_batches = grab_batch(r1_no_demo)

demo_batch_df = pl.DataFrame({"batch": demo_batches}).with_row_index()
no_demo_batch_df = pl.DataFrame({"batch": no_demo_batches}).with_row_index()

print(demo_batch_df)
print(no_demo_batch_df)
print(no_demo_batch_df[15].select(pl.col.batch).item())

#demo_batch_df.write_csv(DATA_DIR / "clean/batched_res_demo.csv")
#no_demo_batch_df.write_csv(DATA_DIR / "clean/batched_res_no_demo.csv")
