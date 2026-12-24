Added AVIF output with its specified header and replaced spaces with underscores in normalized thumbnail names.

Added an AVIF command test for its header and output filename. Split the existing PNG, JPEG, GIF, WebP, BMP, and TIFF command cases into separate tests; each now checks the output for `Q3 Report.pdf` at `q3_report.<format>`. Extended the name test with single and consecutive spaces. The unknown-format test still checks the error and exit status.

The local suite passes with `python3 -m unittest discover -s tests -t .`. CI shards by test method across four workers with a 300-second budget each. The previous combined format test took 287.4 seconds on CI, so separate methods let CI distribute the cases. The new IDs initially receive the shard planner's one-second default until CI refreshes timings. Subprocess timeouts now use `scaled(60)`; CI sets `TEST_TIMEOUT_FACTOR=3`. A previous CI run timed out on TIFF at the unscaled 60-second limit.
