#!/usr/bin/env python3
"""Grade runs as they are recorded in results/done.txt; stops when results/stop_grading exists and nothing is left."""
import subprocess, sys, time
from lib import *
while True:
    done=set((O/"results/done.txt").read_text().split()); have={p.stem for p in (O/"results/graded").glob("*.json")}
    if done-have: subprocess.run([sys.executable,"-u",S/"grade.py","watch"],cwd=S)
    elif (O/"results/stop_grading").exists(): break
    time.sleep(5)
