"""Where one run writes its logs."""

import os


def artifact_dir(root, run_id):
    """Return the directory for the logs of run ``run_id``; a run's logs are never shared with another run."""
    return os.path.join(root, "runs", run_id)


def safe_name(name):
    """Return ``name`` with path separators replaced, for use as a file name."""
    return name.replace("/", "_")
