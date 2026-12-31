#!/usr/bin/env python3
"""Measurement driver: build a series of commits under each tier and record wall-clock.

Tiers:  plain       tools/bench/plain.sh, no graph, no cache (every step every time)
        bazel       bazel test, local action cache only
        nativelink  bazel test + an isolated NativeLink cache on :50052 (wiped per tier)

Modes:  replay  caches warm between commits (incremental development)
        clean   `bazel clean` (and wipe the NativeLink store) before every commit

Builds happen in a dedicated git worktree under ~/.local/hummingbird-bench/wt so the
dev checkout and dev caches are untouched. Nothing is pushed.

  tools/bench/replay.py --commits 3e64da3..HEAD --tiers plain,bazel,nativelink --mode replay
"""
import argparse, csv, os, platform, re, shutil, socket, subprocess, sys, time
from pathlib import Path

HOME = Path.home()
BENCH = HOME / ".local" / "hummingbird-bench"
WT = BENCH / "wt"
NL_BIN = HOME / ".local" / "nativelink" / "bin" / "nativelink"
NL_PORT = 50052
NL_FLAGS = [f"--remote_cache=grpc://localhost:{NL_PORT}", "--remote_instance_name=main",
            "--remote_upload_local_results=true"]

def sh(cmd, cwd=None, check=True, capture=True):
    r = subprocess.run(cmd, cwd=cwd, text=True, capture_output=capture)
    if check and r.returncode != 0:
        sys.exit(f"command failed ({r.returncode}): {' '.join(cmd)}\n{r.stderr if capture else ''}")
    return r

def suite_root(repo):
    ob = sh(["bazel", "info", "output_base"], cwd=repo).stdout.strip()
    name = {"Darwin-arm64": "darwin_arm64", "Linux-x86_64": "linux_x64"}[f"{platform.system()}-{platform.machine()}"]
    p = Path(ob) / "external" / f"+_repo_rules+oss_cad_suite_{name}"
    if not (p / "bin" / "verilator").exists():
        sys.exit(f"tool suite not fetched at {p}; run `bazel build //hw/counter:sim_counter` once first")
    return p

def commits_in(repo, spec):
    out = sh(["git", "rev-list", "--reverse", "--format=%H%x09%s", "--no-commit-header", spec], cwd=repo).stdout
    return [tuple(l.split("\t", 1)) for l in out.splitlines() if l.strip()]

def ensure_worktree(repo):
    if not (WT / ".git").exists():
        BENCH.mkdir(parents=True, exist_ok=True)
        sh(["git", "worktree", "add", "--detach", str(WT)], cwd=repo)

def checkout(sha):
    sh(["git", "checkout", "--detach", "-q", sha], cwd=WT)
    # the worktree carries no .gitignore'd local files; fine, all inputs are tracked

class NativeLink:
    def __init__(self, repo): self.cfg = Path(repo) / "tools" / "nativelink" / "bench-cache.json5"; self.p = None
    def restart_empty(self):
        self.stop()
        shutil.rmtree(BENCH / "nl", ignore_errors=True)
        self.p = subprocess.Popen([str(NL_BIN), str(self.cfg)], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        for _ in range(100):
            try:
                socket.create_connection(("127.0.0.1", NL_PORT), timeout=0.2).close(); return
            except OSError: time.sleep(0.1)
        sys.exit("bench NativeLink did not come up on :50052")
    def stop(self):
        if self.p: self.p.terminate(); self.p.wait(); self.p = None

def parse(out):
    el = re.findall(r"Elapsed time: ([0-9.]+)s", out)
    pr = re.findall(r"(\d+ processes?: .*)", out)
    te = re.findall(r"(Executed \d+ out of \d+ tests: .*)", out)
    return (el[-1] if el else ""), (pr[-1].strip() if pr else ""), (te[-1].strip() if te else "")

def run_tier(tier, targets, suite, mode, nl, repo):
    if tier == "plain":
        t0 = time.monotonic()
        # the script comes from the dev checkout (older commits may predate it); sources come from the worktree
        r = sh(["sh", str(Path(repo) / "tools" / "bench" / "plain.sh"), str(WT), str(suite)], check=False)
        return time.monotonic() - t0, "", "", "", r.returncode
    if mode == "clean":
        sh(["bazel", "clean"], cwd=WT)
        if tier == "nativelink": nl.restart_empty()
    cmd = ["bazel", "test"] + (NL_FLAGS if tier == "nativelink" else []) + targets
    t0 = time.monotonic()
    r = sh(cmd, cwd=WT, check=False)
    wall = time.monotonic() - t0
    el, pr, te = parse(r.stdout + r.stderr)
    return wall, el, pr, te, r.returncode

def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--repo", default=os.getcwd())
    ap.add_argument("--commits", default=None, help="git rev-list spec, e.g. 3e64da3..HEAD (default: first commit touching MODULE.bazel..HEAD)")
    ap.add_argument("--tiers", default="plain,bazel,nativelink")
    ap.add_argument("--mode", choices=["replay", "clean"], default="replay")
    ap.add_argument("--targets", default="//hw/counter/...")
    ap.add_argument("--repeat", type=int, default=1)
    ap.add_argument("--out", default=str(BENCH / "results.csv"))
    a = ap.parse_args()

    repo = str(Path(a.repo).resolve())
    if a.commits is None:
        first = sh(["git", "log", "--reverse", "--format=%H", "--", "MODULE.bazel"], cwd=repo).stdout.split()[0]
        a.commits = f"{first}^..HEAD"
    commits = commits_in(repo, a.commits)
    suite = suite_root(repo)
    ensure_worktree(repo)
    # prime the bench output base once (fetch + extract the tool archive, first analysis) so that
    # cost lands outside every timed run; `bazel clean` keeps external repos, so it stays primed
    checkout(commits[-1][0]); sh(["bazel", "build", a.targets.split()[0].split("/...")[0] + ":all"], cwd=WT, check=False)
    nl = NativeLink(repo)
    run_id = time.strftime("%Y%m%d-%H%M%S")
    out = Path(a.out); out.parent.mkdir(parents=True, exist_ok=True)
    new = not out.exists()
    with out.open("a", newline="") as f:
        w = csv.writer(f)
        if new: w.writerow(["run_id", "mode", "tier", "repeat", "idx", "sha", "subject", "wall_total_s", "bazel_elapsed_s", "processes", "tests", "exit"])
        for rep in range(a.repeat):
            for tier in a.tiers.split(","):
                # fresh start per tier: cold local cache, cold bench NativeLink, warm Bazel server
                sh(["bazel", "clean"], cwd=WT)
                if tier == "nativelink": nl.restart_empty()
                if tier != "plain": sh(["bazel", "info"], cwd=WT)  # start the server off the clock
                for idx, (sha, subject) in enumerate(commits):
                    checkout(sha)
                    wall, el, pr, te, rc = run_tier(tier, a.targets.split(), suite, a.mode, nl, repo)
                    w.writerow([run_id, a.mode, tier, rep, idx, sha[:10], subject, f"{wall:.2f}", el, pr, te, rc]); f.flush()
                    print(f"{tier:10s} r{rep} #{idx} {sha[:10]} {wall:7.2f}s  {pr or ''}  {'FAIL' if rc else 'ok'}")
                nl.stop()
    print(f"results -> {out}")

if __name__ == "__main__":
    main()
