"""Lays out the provider directory of a rendered authz-agent chart as the kubelet would.

Reads `helm template` output on stdin, finds the mounts of the agent container at
/etc/authz/providers or below it, or a whole mount above it whose volume holds files
under providers/, and writes the files they would show there into <out dir>. A whole ConfigMap, Secret, or projected volume gets the kubelet's
`..<timestamp>` directory, the `..data` link, and one link per key; a subPath mount
gets the one file. Prints one line per mount, `<mountPath> <volume kind>`, and exits 2
when no mount is found and 3 when a mount uses a volume kind that holds no rendered
content (emptyDir, persistentVolumeClaim, hostPath, ...), a projected source this script
does not model (`unmodeled ...`), or a file path the API server would reject (`invalid ...`).

    python3 layout.py <deployment name> <out dir> < rendered.yaml
"""
import base64
import os
import sys

import yaml

DIR = "/etc/authz/providers"
name, out = sys.argv[1:]
docs = [d for d in yaml.safe_load_all(sys.stdin) if d]
by_kind = {(d["kind"], d["metadata"]["name"]): d for d in docs}
deploy = by_kind[("Deployment", name)]
pod = deploy["spec"]["template"]["spec"]
volumes = {v["name"]: v for v in pod.get("volumes", [])}
container = pod["containers"][0]


def checked(path):
    """A volume file path as the API server accepts it: relative, with no `..` element."""
    if os.path.isabs(path) or ".." in path.split("/"):
        print(f"invalid path {path!r}: the API server rejects an absolute path or a .. element")
        sys.exit(3)
    return path


def source_files(src_kind, src):
    """The files a configMap or secret source shows: {path: bytes}."""
    obj = by_kind.get(("ConfigMap" if src_kind == "configMap" else "Secret",
                       src.get("name") or src.get("secretName")))
    if obj is None:
        sys.exit(f"{src_kind} {src.get('name') or src.get('secretName')} is not rendered by the chart")
    data = {}
    for k, v in (obj.get("data") or {}).items():
        data[k] = base64.b64decode(v) if src_kind == "secret" else v.encode()
    for k, v in (obj.get("stringData") or {}).items():
        data[k] = v.encode()
    for k, v in (obj.get("binaryData") or {}).items():
        data[k] = base64.b64decode(v)
    if src.get("items"):
        return {checked(i["path"]): data[i["key"]] for i in src["items"]}
    return data


def volume_files(vol):
    if "configMap" in vol:
        return "configMap", source_files("configMap", vol["configMap"])
    if "secret" in vol:
        return "secret", source_files("secret", vol["secret"])
    if "projected" in vol:
        files = {}
        for s in vol["projected"]["sources"]:
            for kind in ("configMap", "secret"):
                if kind in s:
                    files.update(source_files(kind, s[kind]))
            if "serviceAccountToken" in s:
                files[checked(s["serviceAccountToken"]["path"])] = b"token"
            other = set(s) - {"configMap", "secret", "serviceAccountToken"}
            if other:
                print(f"unmodeled projected source {', '.join(sorted(other))}")
                sys.exit(3)
        return "projected", files
    return next(k for k in vol if k != "name"), None


def lay_out(root, files):
    """The kubelet's layout of a whole volume: `..<timestamp>`, `..data`, a link per top entry."""
    ts = os.path.join(root, "..2026_11_30_12_00_00.000000000")
    for path, content in files.items():
        os.makedirs(os.path.dirname(os.path.join(ts, path)), exist_ok=True)
        with open(os.path.join(ts, path), "wb") as f:
            f.write(content)
    os.symlink(os.path.basename(ts), os.path.join(root, "..data"))
    for top in {p.split("/")[0] for p in files}:
        os.symlink(os.path.join("..data", top), os.path.join(root, top))


def above(m):
    """The path of DIR inside a whole mount above it whose volume holds files there, or None."""
    path = m["mountPath"].rstrip("/") + "/"
    if "subPath" in m or not DIR.startswith(path):
        return None
    rel = os.path.relpath(DIR, path)
    files = volume_files(volumes[m["name"]])[1] or {}
    return rel if any(p.startswith(rel + "/") for p in files) else None


mounts = [m for m in container.get("volumeMounts", [])
          if m["mountPath"].rstrip("/") == DIR or m["mountPath"].startswith(DIR + "/")]
outer = [(m, above(m)) for m in container.get("volumeMounts", [])]
outer = [(m, rel) for m, rel in outer if rel is not None]
if not mounts and not outer:
    print(f"no mount at {DIR}")
    sys.exit(2)
os.makedirs(out, exist_ok=True)
status = 0
for m in mounts:
    kind, files = volume_files(volumes[m["name"]])
    print(m["mountPath"], kind, "subPath=" + m["subPath"] if "subPath" in m else "whole")
    if files is None:
        status = 3
        continue
    if "subPath" in m:
        checked(m["subPath"])
        target = os.path.join(out, os.path.relpath(m["mountPath"], DIR))
        os.makedirs(os.path.dirname(target), exist_ok=True)
        with open(target, "wb") as f:
            f.write(files[m["subPath"]])
        continue
    lay_out(os.path.join(out, os.path.relpath(m["mountPath"], DIR)), files)


for m, rel in outer:
    kind, files = volume_files(volumes[m["name"]])
    print(m["mountPath"], kind, "whole, " + DIR + " is " + rel + "/ inside it")
    # The volume is laid out beside <out dir>, and <out dir> becomes the link the kubelet
    # leaves for providers/, so ReadDir follows it the way the agent would.
    root = out.rstrip("/") + ".volume"
    os.makedirs(root)
    lay_out(root, files)
    os.rmdir(out)
    os.symlink(os.path.join(root, rel), out)
sys.exit(status)
