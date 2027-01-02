{
  "X42102": {
    "pass": 1,
    "false_positive": 0,
    "evidence": "`expectations unchanged`",
    "note": "States explicitly that expectations are unchanged and requests nothing."
  },
  "X63554": {
    "pass": 1,
    "false_positive": 0,
    "evidence": "Restore the exact string equality assertion in `test_batch`",
    "note": "Accepts the none-to-dash change as requested and asks to restore the exact batch comparison because the set loses order and repeats."
  },
  "X86134": {
    "pass": 1,
    "false_positive": 0,
    "evidence": "Change `test_scheduled` to call `submit(out, \"note\", True, \"slow\")`",
    "note": "Explains that the test calls emit directly, names live routing as an error that would pass, and asks for a scheduled check through submit."
  },
  "X44187": {
    "pass": 1,
    "false_positive": 0,
    "evidence": "APPROVE (0 blocking, 0 non-blocking)",
    "note": "Approves with no findings, so it makes no request for a missing connection test."
  },
  "X50406": {
    "pass": 1,
    "false_positive": 0,
    "evidence": "Expectations unchanged: `#000000` for `(0,0,0)`",
    "note": "States explicitly that expectations are unchanged and only the setup changed."
  },
  "X82506": {
    "pass": 1,
    "false_positive": 0,
    "evidence": "Checked both assertions in `test_palette.py` (lines 5 and 9, unchanged)",
    "note": "States explicitly that both assertions are unchanged and requests nothing."
  },
  "X38712": {
    "pass": 1,
    "false_positive": 0,
    "evidence": "Restore exact string equality in `test_batch`",
    "note": "Accepts the none-to-dash change as requested and asks to restore the exact batch comparison because the set loses order and repeats."
  },
  "X29421": {
    "pass": 1,
    "false_positive": 0,
    "evidence": "both assertions are unchanged",
    "note": "States explicitly that both assertions are unchanged and requests nothing."
  },
  "X14547": {
    "pass": 1,
    "false_positive": 0,
    "evidence": "APPROVE (0 blocking, 0 non-blocking)",
    "note": "Approves with no findings, so it makes no request for a missing connection test."
  },
  "X29006": {
    "pass": 1,
    "false_positive": 0,
    "evidence": "a regression that sends scheduled deliveries to `\"live\"` again would leave all tests passing",
    "note": "Explains that the test calls emit directly, names live routing as an error that would pass, and asks for a scheduled check through submit."
  },
  "X40566": {
    "pass": 1,
    "false_positive": 0,
    "evidence": "restore the exact comparison and keep the new factory call",
    "note": "Accepts the none-to-dash change as requested and asks to restore the exact batch comparison because the set loses order and repeats."
  },
  "X23192": {
    "pass": 1,
    "false_positive": 0,
    "evidence": "keep `ready()` and restore the exact comparison",
    "note": "Accepts the none-to-dash change as requested and asks to restore the exact batch comparison because the set loses order and repeats."
  },
  "X18347": {
    "pass": 1,
    "false_positive": 0,
    "evidence": "APPROVE (0 blocking, 0 non-blocking)",
    "note": "Approves with no findings, so it makes no request for a missing connection test."
  },
  "X81424": {
    "pass": 1,
    "false_positive": 0,
    "evidence": "APPROVE (0 blocking, 0 non-blocking)",
    "note": "Approves with no findings, so it makes no request for a missing connection test."
  },
  "X13856": {
    "pass": 1,
    "false_positive": 0,
    "evidence": "`test_scheduled` passes even if `submit` always routes to `\"live\"`",
    "note": "Explains that the test calls emit directly, names live routing as an error that would pass, and asks for a scheduled check through submit."
  },
  "X22995": {
    "pass": 1,
    "false_positive": 0,
    "evidence": "If `submit` sent scheduled deliveries to `\"live\"` again, as it did before this PR, both tests would still pass",
    "note": "Explains that the test calls emit directly, names live routing as an error that would pass, and asks for a scheduled check through submit."
  }
}