def spacing(job):
    """Return the gutter and bleed in millimeters for a print job loaded from JSON."""
    return job.get("gutter", 8), job.get("bleed", 0)
