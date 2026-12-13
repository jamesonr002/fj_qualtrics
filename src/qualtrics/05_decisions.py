# ===============================================
# Program: 05_decisions.py
# Author: Jameson Roth
# Date: 2026 12 12
# Description: Get set of employees invited back for r2
# ===============================================

from qualtrics.config import DATA_DIR
import polars as pl
import polars.selectors as cs
import json

r1_pop = (
    pl.read_csv(DATA_DIR / "clean/r1_pop.csv")
    .filter(pl.col.sep_rand == 1, pl.col.hard == 1)
    .select(
        pl.col.prolific_pid,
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

# DONE: decide which duplicate batch to take decisions from, jettison the other
# DONE: note which two resumes were duplicated from the no demo batch of 18,
## and take these out of the last no demo batch

decisions = pl.read_excel(
    DATA_DIR / "raw/employer_12_9_decisions.xlsx"
).sort(pl.col.demo_rand, pl.col.batchid.cast(pl.Int64)).with_row_index()
print(decisions.columns)

# Removed ID specified in notes
bad_duplicate_id = decisions.filter(pl.col.demo_rand == "1", pl.col.batchid == "4").select(
    pl.col.index, pl.col.prolific_pid
)["prolific_pid"][0]
#print(bad_duplicate_id)

decisions = decisions.remove(pl.col.prolific_pid == bad_duplicate_id)
#print(decisions.filter(pl.col.batchid == '4'))

decisions_list = []
for r in decisions.select(cs.ends_with("retain")).rows():
    for i in range(20):
        decisions_list.append(r[i])

indices = []
for r in decisions.select(pl.col.batch).rows():
    for i in range(20):
        batch = json.loads(r[0])
        indices.append(batch[i]["index"])
# This gives us a decisions list and an indices list which line up perfectly

# Confirming that all 618 unique indices are in the decision set
## The list WITH duplicates is length 640 -> 618 unique + 20 from 1 accidentally repeated batch
## + 2 purposefully repeated to fill in the last no demo set (n=18)
## After removing accidentally repeated batch -> n = 620 set(n) = 618
print(len(indices))
print(len(set(indices)))
# Also already checked that the indices between the resumes and the r1_pop dataframe are the same

keep = []

for i in range(620):
    if (decisions_list[i] == "1") & (indices[i] not in keep):
        keep.append(indices[i])
print(len(keep))

invite_back = r1_pop.filter(pl.col.index.is_in(keep))
print(invite_back)

invite_back.write_csv(DATA_DIR / "clean/invite_back.csv")
list_ids = invite_back.select(pl.col.prolific_pid)

list_ids.write_csv(DATA_DIR / "clean/invite_back_list.csv")
