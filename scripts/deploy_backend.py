#!/usr/bin/env python3
"""Publish a validated local static build, or an explicit Pages artifact, to backend."""
import argparse
import gzip
import hashlib
import json
import re
import shlex
import shutil
import subprocess
import tarfile
import tempfile
import urllib.request
from datetime import datetime, timezone
from pathlib import Path

from technology import OUTPUT_FILES

ROOT = Path(__file__).resolve().parents[1]
REPOSITORY = "magicrelic/research-workshop"
PAGES = "https://magicrelic.github.io/research-workshop/"
PUBLIC = "https://transagent.sutpc.com/subapp/research-workshop/"
REMOTE_ROOT = "/lvmdata/transagent/research-workshop"
GATEWAY = "/lvmdata/transagent/embodied-intelligence/releases/20260908t112602/deploy/backend/gateway-nginx.conf"


def run(args, *, capture=False, input=None):
    result = subprocess.run(args, input=input, check=True, stdout=subprocess.PIPE if capture else None)
    return result.stdout if capture else None


def json_command(args):
    return json.loads(run(args, capture=True))


def fetch(url, *, direct=False):
    request = urllib.request.Request(url, headers={"Accept-Encoding": "gzip", "User-Agent": "research-workshop-deploy/1"})
    opener = urllib.request.build_opener(urllib.request.ProxyHandler({})) if direct else urllib.request.build_opener()
    with opener.open(request, timeout=30) as response:
        body = response.read()
        return gzip.decompress(body) if response.headers.get("Content-Encoding") == "gzip" else body


def gateway_config(current):
    block = (ROOT / "deploy/backend/gateway-location.conf").read_text()
    marked = r"        # research-workshop:begin\n.*?        # research-workshop:end\n\n"
    if re.search(marked, current, re.S):
        return re.sub(marked, lambda _: block, current, count=1, flags=re.S)
    if "/subapp/research-workshop" in current:
        raise ValueError("An unmanaged research-workshop route already exists")
    anchor = "        location / {\n            return 404;\n        }"
    if current.count(anchor) != 1:
        raise ValueError("Gateway layout changed; review its default location before deployment")
    return current.replace(anchor, block + anchor)


def artifact(directory, run_id):
    info = json_command(["gh", "run", "view", str(run_id), "--repo", REPOSITORY,
                         "--json", "headSha,conclusion,workflowName"])
    if info["conclusion"] != "success" or info["workflowName"] != "Publish research site":
        raise ValueError("Only a successful Pages publication can be mirrored")
    run(["gh", "run", "download", str(run_id), "--repo", REPOSITORY,
         "--name", "github-pages", "--dir", str(directory / "artifact")])
    public = directory / "public"
    with tarfile.open(directory / "artifact/artifact.tar") as archive:
        for entry in archive.getmembers():
            path = Path(entry.name)
            if path.is_absolute() or ".." in path.parts or not (entry.isfile() or entry.isdir()):
                raise ValueError("Unsafe file in Pages artifact")
        archive.extractall(public, filter="data")
    index = (public / "index.html").read_bytes()
    if fetch(PAGES) != index:
        raise ValueError("Pages changed or its edge cache has not updated; retry with the current successful run")
    return info["headSha"], public, prepare_public(public)


def prepare_public(public):
    index = (public / "index.html").read_bytes()
    manifest = json.loads(re.search(r"window.RESEARCH_DATA=(.*?);\n", index.decode())[1])
    prefix = manifest["dataPath"]
    if not re.fullmatch(r"assets/data/v\d+", prefix):
        raise ValueError("Invalid data directory")
    allowed = {"index.html", "robots.txt", "assets/version.json", "assets/app.js", "assets/style.css", "assets/brand.svg"}
    for relative in set(re.findall(r'(?:href|src)="(assets/[^"<>]+)"', index.decode())):
        match = re.fullmatch(r"assets/(?:app|style|brand)\.([a-f0-9]{12})\.(?:js|css|svg)", relative)
        if not match or hashlib.sha256((public / relative).read_bytes()).hexdigest()[:12] != match[1]:
            raise ValueError("Invalid versioned page asset")
        allowed.add(relative)
    revision = manifest["revision"]
    if json.loads((public / "assets/version.json").read_text())["revision"] != revision:
        raise ValueError("Page and version endpoint differ")
    redirect = "(()=>{const u=new URL(location.href);u.searchParams.set('v'," + json.dumps(revision) + ");location.replace(u.href);})();\n"
    for name, version in manifest["resources"].items():
        if not re.fullmatch(r"[a-z][a-z0-9-]*", name):
            raise ValueError("Invalid resource name")
        relative = f"{prefix}/{name}.{version}.js"
        if hashlib.sha256((public / relative).read_bytes()).hexdigest()[:12] != version:
            raise ValueError(f"Resource checksum mismatch: {name}")
        allowed.add(relative)
    for path in (public / prefix).glob("*.js"):
        relative = str(path.relative_to(public))
        if relative not in allowed:
            if not re.fullmatch(r"[a-z][a-z0-9-]*\.js", path.name) or path.read_text() != redirect:
                raise ValueError("Unexpected data resource in Pages artifact")
            allowed.add(relative)
    allowed.update("technology/" + name for name in OUTPUT_FILES)
    actual = {str(path.relative_to(public)) for path in public.rglob("*") if path.is_file()}
    if actual != allowed:
        raise ValueError("The artifact contains missing or unexpected files")
    hashes = {}
    for relative in sorted(allowed):
        path = public / relative
        content = path.read_bytes()
        hashes[relative] = hashlib.sha256(content).hexdigest()
        if len(content) >= 512:
            path.with_name(path.name + ".gz").write_bytes(gzip.compress(content, compresslevel=6, mtime=0))
    return hashes


def local_artifact(directory, source):
    source = source.resolve()
    if not (source / "index.html").is_file():
        raise ValueError("Build the site before publishing")
    if any(path.is_symlink() for path in source.rglob("*")):
        raise ValueError("Static build must not contain symbolic links")
    public = directory / "public"
    shutil.copytree(source, public)
    hashes = prepare_public(public)
    digest = hashlib.sha256(json.dumps(hashes, sort_keys=True).encode()).hexdigest()
    return "local-" + digest[:16], public, hashes


def deploy(args):
    ssh = ["ssh", "-o", "BatchMode=yes", "-o", "ConnectTimeout=10", args.host]
    with tempfile.TemporaryDirectory(prefix="research-workshop-backend-") as temporary:
        directory = Path(temporary)
        if args.run_id is None:
            revision, public, hashes = local_artifact(directory, args.public_dir or ROOT / "public")
        else:
            revision, public, hashes = artifact(directory, args.run_id)
        base_release = run([*ssh, "readlink " + shlex.quote(REMOTE_ROOT + "/current")], capture=True).decode().strip()
        if args.expected_release and base_release != "releases/" + args.expected_release:
            raise ValueError("Backend changed after review; refresh the publication base")
        if args.technology_only:
            previous = json.loads(run([*ssh, "cat " + shlex.quote(REMOTE_ROOT + "/current/release.json")], capture=True))
            old_main = {name: value for name, value in previous["files"].items() if not name.startswith("technology/")}
            new_main = {name: value for name, value in hashes.items() if not name.startswith("technology/")}
            if old_main != new_main:
                raise ValueError("Technology-only publication would change the main site")
        release = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%SZ") + "-" + revision[:12]
        remote_release = REMOTE_ROOT + "/releases/" + release
        current = run([*ssh, "cat " + shlex.quote(GATEWAY)], capture=True)
        candidate = directory / "gateway-nginx.conf"
        candidate.write_text(gateway_config(current.decode()))
        record = {"revision": revision, "source": "local" if args.run_id is None else "github-pages",
                  "pages_run": args.run_id, "pages": PAGES, "public": PUBLIC,
                  "release": release, "files": hashes}
        (directory / "release.json").write_text(json.dumps(record, indent=2) + "\n")
        run([*ssh, "mkdir -p " + shlex.quote(remote_release + "/public") + " " + shlex.quote(REMOTE_ROOT + "/deploy") + " " + shlex.quote(remote_release + "/deploy")])
        run(["rsync", "-a", "--chmod=D755,F644", str(public) + "/", args.host + ":" + remote_release + "/public/"])
        for source, destination in [(directory / "release.json", remote_release + "/release.json"),
                                    (candidate, remote_release + "/gateway-nginx.conf"),
                                    (ROOT / "deploy/backend/compose.yaml", remote_release + "/deploy/compose.yaml"),
                                    (ROOT / "deploy/backend/nginx.conf", remote_release + "/deploy/nginx.conf")]:
            run(["scp", "-q", str(source), args.host + ":" + destination])
        expected = hashlib.sha256(current).hexdigest()
        activate = f'''set -eu
root={shlex.quote(REMOTE_ROOT)}
release={shlex.quote(remote_release)}
gateway={shlex.quote(GATEWAY)}
exec 9>"$root/.deploy.lock"
flock -n 9
chmod 755 "$root" "$root/releases" "$release" "$release/public" "$release/deploy" "$root/deploy"
chmod 644 "$release/deploy/compose.yaml" "$release/deploy/nginx.conf"
docker run --rm --network host --read-only --user 101:101 --cap-drop ALL \
    --security-opt no-new-privileges:true --tmpfs /tmp:mode=1777,uid=101,gid=101 \
    -v "$root:/srv/workshop:ro,z" -v "$release/deploy/nginx.conf:/etc/nginx/nginx.conf:ro,z" \
    --entrypoint nginx transagent-subapp-gateway:1.0.0 -t
previous=$(readlink "$root/current" || true)
[ "$previous" = {shlex.quote(base_release)} ] || {{ echo 'Backend changed during publication; rebuild from its current release' >&2; exit 1; }}
recreate=
for name in compose.yaml nginx.conf; do
    if ! cmp -s "$root/deploy/$name" "$release/deploy/$name"; then recreate=--force-recreate; fi
    if [ -f "$root/deploy/$name" ]; then cp -p "$root/deploy/$name" "$release/$name.previous"; fi
    cp "$release/deploy/$name" "$root/deploy/$name"
done
chmod 644 "$root/deploy/compose.yaml" "$root/deploy/nginx.conf"
ln -s "releases/{release}" "$root/current.next"
mv -Tf "$root/current.next" "$root/current"
cd "$root/deploy"
if ! docker compose up -d $recreate --wait --wait-timeout 45; then
    if [ -n "$previous" ]; then
        for name in compose.yaml nginx.conf; do cp "$release/$name.previous" "$root/deploy/$name"; done
        ln -s "$previous" "$root/current.rollback"
        mv -Tf "$root/current.rollback" "$root/current"
        docker compose up -d --force-recreate --wait --wait-timeout 45
    fi
    exit 1
fi
curl --fail --silent --show-error http://127.0.0.1:18002/healthz
[ "$(curl --fail --silent --show-error http://127.0.0.1:18002/index.html | sha256sum | cut -d ' ' -f1)" = {hashes['index.html']} ]
[ "$(sha256sum "$gateway" | cut -d ' ' -f1)" = {expected} ] || {{ echo 'Gateway changed; retry after reviewing it' >&2; exit 1; }}
cp -p "$gateway" "$release/gateway.previous.conf"
cp "$release/gateway-nginx.conf" "$gateway"
if ! docker exec transagent-subapp-gateway nginx -t; then
    cp "$release/gateway.previous.conf" "$gateway"
    exit 1
fi
docker exec transagent-subapp-gateway nginx -s reload
curl --fail --silent --show-error http://10.10.180.26:8013/healthz
'''
        run([*ssh, "sh -s"], input=activate.encode())
        if fetch(PUBLIC, direct=True) != (public / "index.html").read_bytes():
            raise ValueError("Public site does not match the published build")
        print(json.dumps({key: record[key] for key in ["public", "revision", "pages_run", "release"]}, ensure_ascii=False))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--host", default="backend", help="SSH host alias")
    source = parser.add_mutually_exclusive_group()
    source.add_argument("--public-dir", type=Path, help="Local static build; defaults to public/")
    source.add_argument("--run-id", type=int, help="Explicit successful Pages run to mirror")
    parser.add_argument("--technology-only", action="store_true", help="Require the main site to remain byte-identical")
    parser.add_argument("--expected-release", help="Backend release used as the publication base")
    arguments = parser.parse_args()
    if not re.fullmatch(r"[A-Za-z0-9_.@-]+", arguments.host):
        parser.error("Invalid SSH host")
    deploy(arguments)
