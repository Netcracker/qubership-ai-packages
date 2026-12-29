# How to reproduce the calculations

The working directory for commands is the experiment root. recount.py requires sibling directories of both studies.
layers.sh and check_defects.py require the source data of the second study on t3code.
GitHub issue files with issue numbers contain the issue body and comments in order, without metadata.

1. `python3 scripts/recount.py` prints the baseline counters. See the end for the comparison of raw and cleaned records.
   On t3code under t3, run `bash scripts/layers.sh` and `python3 scripts/check_defects.py`.
2. In a clean copy of the experiment without results in pack, run `python3 scripts/patches.py`,
   then `python3 scripts/stage.py 1 2 3`. The baseline directory points to results/input/agent-packages.
   Snapshots were obtained via git archive 86ee2b90. The script applies each patch separately to a copy of the skill.
   The exact input for each run is in pack/ID/TASK.md, and the outer instruction is in prompts/delegate.txt.
3. Reproducing the answers requires separate sessions on t3code with the same providers and parameters from results/status.
   One row of key.csv corresponds to one session. D and E mean A and B without the threshold message.
   For new reviewer answers, after all reviews finish, run `python3 scripts/blind.py`, then
   separately give judge1 and judge2 their TASK.md and reports.json. For the rules check, the original skills,
   all patches, and prompts/rules.txt were used. Do not mix rerun answers with the originals.
4. To reproduce the Go scoring on t3code, create the TMPDIR directory from job.sh under user t3.
   From the root of the server copy, run `bash scripts/job.sh base >base.out 2>&1`,
   then `bash scripts/job.sh full >full.out 2>&1`. Each call goes through the shared machine-run lock.
   For long runs, use nohup with closed stdin. On success, 0 is written to the corresponding .done file.
   Move the full.out output for collect.py into results/full.out, and leave the logs directory at the root.
   In the Go profile, the last number of a block shows whether it executed. Defect rows follow the order of the held lists,
   zero-indexed. The call counter is enabled only in the separate count run.
5. Without running tests, `python3 scripts/collect.py` assembles results/runs.csv and prints group sums.
   `python3 scripts/verify.py` re-checks them against the raw logs and verifies the hashes of the recorded plan.
   Do not run regeneration on top of the saved experiment.

Additional checks after the main run are executed by bash scripts/points.sh and bash scripts/double.sh
in the server copy. The first uses the full working directories and writes separate point logs.
The second creates one more package. Both use the same machine-run. When finished, delete your empty TMPDIR.
