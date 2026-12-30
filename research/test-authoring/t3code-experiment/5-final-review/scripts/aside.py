#!/usr/bin/env python3
"""aside.py REVIEWER RUNDIR PROMPTFILE STREAM: run one side task (sort, grading) in the same jail; RUNDIR is /mnt."""
import sys
from pathlib import Path
from review import run
rev,d,prompt,stream=sys.argv[1:]; Path(d,"repo").mkdir(parents=True,exist_ok=True); print(run(d,rev,Path(prompt).read_text(),stream,1500))
