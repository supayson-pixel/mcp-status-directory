#!/usr/bin/env python3
"""Daily MCP directory health check orchestrator (idempotent for a UTC day)."""
import json, math, os, re, subprocess, sys, datetime as dt, urllib.request, urllib.error

ROOT = "/workspace/mcp-directory"
os.chdir(ROOT)
SITE = "https://mcp-status-directory.netlify.app"
SITE_ID = "86b5e113-79ae-4061-8113-8387da393b12"
PP = {"<=30d": 25, "30-90d": 15, "90-365d": 5, ">365d": 0}

def sh(cmd, check=True):
    p = subprocess.run(cmd, shell=True, text=True, capture_output=True)
    if check and p.returncode != 0:
        raise RuntimeError(f"cmd failed ({p.returncode}): {cmd}\n{p.stdout[-2000:]}\n{p.stderr[-2000:]}")
    return p

def utc_today():
    return dt.datetime.now(dt.timezone.utc).date().isoformat()

def live_check_stamp():
    last = -1
    for _ in range(3):
        try:
            with urllib.request.urlopen(SITE + "/status.html", timeout=30) as r:
                body = r.read().decode("utf-8", "replace")
                code = r.status
            m = re.search(r"Check run <b>([^<]+)</b>", body)
            return code, (m.group(1) if m else None)
        except urllib.error.HTTPError as e:
            last = e.code
            if e.code and e.code < 500:
                return e.code, None
        except Exception:
            last = -1
    return last, None

def score_of(s):
    if not s.get("exists"):
        return 0
    st = round(10 * math.log10(s["stars"]) / 5) if s.get("stars", 0) > 0 else 0
    return 25 + (0 if s.get("archived") else 20) + PP.get(s.get("push"), 0) + (20 if s.get("package") else 0) + st

def label_of(s):
    if not s.get("exists"):
        return "Broken"
    return "Archived" if s.get("archived") else "Healthy" if s["score"] >= 75 else "Stale" if s["score"] >= 40 else "Broken"

def bucket(p, now):
    if not p:
        return ">365d"
    d = (now - dt.datetime.fromisoformat(p.replace("Z", "+00:00"))).days
    return "<=30d" if d <= 30 else "30-90d" if d <= 90 else "90-365d" if d <= 365 else ">365d"

def gh_repo(repo, tok):
    url = f"https://api.github.com/repos/{repo}"
    h = {"User-Agent": "mcp-status-refresh", "Authorization": "token " + tok, "Accept": "application/vnd.github+json"}
    last = None
    for _ in range(3):
        try:
            with urllib.request.urlopen(urllib.request.Request(url, headers=h), timeout=30) as r:
                return r.status, json.loads(r.read())
        except urllib.error.HTTPError as e:
            if e.code == 404:
                return 404, None
            last = e.code
        except Exception as e:
            last = str(e)
    return -1, last

def counts_of(servers):
    c = {k: 0 for k in ["Healthy", "Stale", "Archived", "Broken"]}
    for s in servers:
        c[s["label"]] = c.get(s["label"], 0) + 1
    return c

def pkg_ver(p):
    if not p or "@" not in p:
        return p
    return p.rsplit("@", 1)[-1]

def pkg_name(p):
    if not p:
        return p
    rest = p.split(":", 1)[-1]
    return rest.rsplit("@", 1)[0]

result = {
    "action": None,
    "notable": [],
    "failures": [],
    "commit": None,
    "deployNeeded": False,
    "summary": "",
}

today = utc_today()
fetch_err = None
for _ in range(3):
    fp = sh("git fetch origin", check=False)
    if fp.returncode == 0:
        fetch_err = None
        break
    fetch_err = (fp.stderr or fp.stdout)[-500:]
else:
    # Transient network failure: continue from the local checkout.
    pass
sb = sh("git status -sb").stdout
# fast-forward if behind
if "behind" in sb.splitlines()[0]:
    sh("git pull --ff-only origin main")

head_subj = sh("git log -1 --format=%s").stdout.strip()
head_hash = sh("git rev-parse --short HEAD").stdout.strip()
dirty = sh("git status --porcelain").stdout.strip()
data = json.load(open("data/servers.json"))
checked = data.get("checked_at", "")
live_code, live_stamp = live_check_stamp()
data_stamp = checked[:16].replace("T", " ") if checked else ""
live_matches = bool(live_stamp and data_stamp and live_stamp.startswith(data_stamp))
# A later commit (orchestrator, revert, weekly note) can sit on top of today's daily check.
# Treat the day as already checked when the data timestamp itself is today.
data_checked_today = str(checked).startswith(today)
daily_today = data_checked_today or head_subj.startswith(f"Daily health check {today}")

branch_line = sb.splitlines()[0] if sb else ""
ahead = "ahead" in branch_line

if daily_today and not dirty and ahead:
    psh = sh("git push origin main", check=False)
    if psh.returncode != 0:
        result["action"] = "push_failed"
        result["failures"].append("git push failed: " + (psh.stderr or psh.stdout)[-1000:])
        print("RESULT_JSON:" + json.dumps(result))
        sys.exit(0)
    ahead = False

# Already checked today: never re-run refresh.py, even if the working tree is dirty
# (for example an uncommitted orchestrator edit). A live mismatch only needs a redeploy.
if data_checked_today:
    result["commit"] = head_hash
    result["checked_at"] = checked
    result["counts"] = counts_of(data["servers"])
    result["servers"] = len(data["servers"])
    result["packages"] = sum(1 for s in data["servers"] if s.get("package"))
    result["liveHttp"] = live_code
    if live_code == 200 and live_matches:
        result["action"] = "skip_already_done"
        result["deployNeeded"] = False
    else:
        result["action"] = "redeploy_only"
        result["deployNeeded"] = True
    print("RESULT_JSON:" + json.dumps(result))
    sys.exit(0)

if daily_today and not dirty and live_code == 200 and live_matches:
    result["action"] = "skip_already_done"
    result["commit"] = head_hash
    result["checked_at"] = checked
    result["counts"] = counts_of(data["servers"])
    result["servers"] = len(data["servers"])
    result["packages"] = sum(1 for s in data["servers"] if s.get("package"))
    result["liveHttp"] = live_code
    print("RESULT_JSON:" + json.dumps(result))
    sys.exit(0)

if daily_today and not dirty and not (live_code == 200 and live_matches):
    result["action"] = "redeploy_only"
    result["deployNeeded"] = True
    result["commit"] = head_hash
    result["checked_at"] = checked
    result["counts"] = counts_of(data["servers"])
    result["servers"] = len(data["servers"])
    result["packages"] = sum(1 for s in data["servers"] if s.get("package"))
    result["liveHttp"] = live_code
    if live_code != 200:
        result["failures"].append(f"Live status page returned HTTP {live_code} before redeploy")
    print("RESULT_JSON:" + json.dumps(result))
    sys.exit(0)

# Resume an interrupted run: uncommitted data already refreshed today, so do not append another changes entry.
chg_log = json.load(open("data/changes.json")) if os.path.exists("data/changes.json") else []
latest_change_today = bool(chg_log) and str(chg_log[0].get("checked_at", "")).startswith(today)
resume = bool(dirty) and latest_change_today and not daily_today

# Full refresh
if resume:
    # Compare against the committed snapshot so the commit message still describes today's delta.
    committed = sh("git show HEAD:data/servers.json").stdout
    prev = json.loads(committed)
else:
    prev = json.load(open("data/servers.json"))
prev_by = {s["repo"]: s for s in prev["servers"]}

if not resume:
    ref = sh("python3 refresh.py", check=False)
    if ref.returncode != 0:
        result["action"] = "refresh_failed"
        result["failures"].append("refresh.py failed: " + (ref.stderr or ref.stdout)[-1500:])
        print("RESULT_JSON:" + json.dumps(result))
        sys.exit(0)

cur = json.load(open("data/servers.json"))
now = dt.datetime.fromisoformat(cur["checked_at"].replace("Z", "+00:00"))
tok = subprocess.run(["gh", "auth", "token"], capture_output=True, text=True).stdout.strip()
retried = []
still_stale = []
for s in cur["servers"]:
    if not s.get("stale_data"):
        continue
    code, d = gh_repo(s["repo"], tok)
    if code == 200 and isinstance(d, dict):
        s["exists"] = True
        s["stars"] = d["stargazers_count"]
        s["archived"] = bool(d["archived"])
        s["pushed_at"] = d["pushed_at"]
        if d.get("full_name", "").lower() != s["repo"].lower():
            s["renamed_to"] = d["full_name"]
        s.pop("stale_data", None)
        s["push"] = bucket(s.get("pushed_at"), now)
        s["score"] = score_of(s)
        s["label"] = label_of(s)
        retried.append(s["repo"])
    elif code == 404:
        s["exists"] = False
        s.pop("stale_data", None)
        s["score"] = 0
        s["label"] = "Broken"
        retried.append(s["repo"] + " (404)")
    else:
        still_stale.append(s["repo"])

if retried:
    cur["servers"].sort(key=lambda s: (s["label"] in ("Archived", "Broken"), -s["score"], -s["stars"]))
    for i, s in enumerate(cur["servers"]):
        s["rank"] = i + 1
    json.dump(cur, open("data/servers.json", "w"), indent=1)
    # reconcile latest changes entry api_errors and score/label diffs vs pre-refresh snapshot
    chg = json.load(open("data/changes.json"))
    if chg and chg[0].get("checked_at") == cur.get("checked_at"):
        chg[0]["api_errors"] = len(still_stale)
        # rebuild change lines for servers whose score/label changed after retry, without duplicating
        existing = set(chg[0].get("changes") or [])
        for s in cur["servers"]:
            p = prev_by.get(s["repo"])
            if not p:
                continue
            if s.get("label") != p.get("label"):
                line = f'{s["repo"]}: {p["label"]} → {s["label"]} ({p["score"]} → {s["score"]})'
                if line not in existing:
                    chg[0]["changes"].append(line)
                    existing.add(line)
            elif s.get("score") != p.get("score"):
                line = f'{s["repo"]}: score {p["score"]} → {s["score"]}'
                # remove stale contradictory score lines for same repo
                chg[0]["changes"] = [x for x in chg[0]["changes"] if not (x.startswith(s["repo"] + ": score ") and x != line)]
                if line not in chg[0]["changes"]:
                    chg[0]["changes"].append(line)
        chg[0]["counts"] = counts_of(cur["servers"])
        chg[0]["packages_verified"] = sum(1 for s in cur["servers"] if s.get("package"))
        json.dump(chg, open("data/changes.json", "w"), indent=1)

gen = sh("python3 gen.py", check=False)
if gen.returncode != 0:
    result["action"] = "gen_failed"
    result["failures"].append("gen.py failed: " + (gen.stderr or gen.stdout)[-1500:])
    print("RESULT_JSON:" + json.dumps(result))
    sys.exit(0)

cur = json.load(open("data/servers.json"))
cnt = counts_of(cur["servers"])
n = len(cur["servers"])
pkgs = sum(1 for s in cur["servers"] if s.get("package"))

label_changes = []
score_changes = []
newly_archived = []
newly_broken = []
redirects = []
bumps = []
for s in cur["servers"]:
    p = prev_by.get(s["repo"])
    if not p:
        continue
    if s.get("renamed_to"):
        redirects.append(s["repo"])
    if p.get("label") != s.get("label"):
        label_changes.append(f'{s["repo"]} {p.get("label")}→{s.get("label")}')
        if s.get("label") == "Archived" and p.get("label") != "Archived":
            newly_archived.append(s)
        if s.get("label") == "Broken" and p.get("label") != "Broken":
            newly_broken.append(s)
    elif s.get("score") != p.get("score"):
        score_changes.append(f'{s["repo"]} score {p.get("score")}→{s.get("score")}')
    op, np_ = p.get("package"), s.get("package")
    if op and np_ and op != np_ and pkg_name(op) == pkg_name(np_):
        bumps.append(f'{pkg_name(np_)} {pkg_ver(op)} to {pkg_ver(np_)}')

parts = [f"Daily health check {today}: {n} servers, {cnt['Healthy']} Healthy / {cnt['Stale']} Stale / {cnt['Archived']} Archived / {cnt['Broken']} Broken, {pkgs} packages"]
if not label_changes:
    parts.append("no status label changes")
else:
    parts.append("; ".join(label_changes))
if score_changes:
    parts.append("; ".join(score_changes[:6]))
if redirects:
    parts.append(", ".join(redirects) + " GitHub still redirect")
msg = "; ".join(parts)
if bumps:
    msg += f" ({len(bumps)} package version bumps)."
else:
    msg += "."

dirty = sh("git status --porcelain").stdout.strip()
if dirty:
    sh("git add -A")
    # commit message via file to avoid quoting issues
    open("/tmp/mcp_commit_msg.txt", "w").write(msg + "\n")
    c = sh("git commit -F /tmp/mcp_commit_msg.txt", check=False)
    if c.returncode != 0:
        result["action"] = "commit_failed"
        result["failures"].append("git commit failed: " + (c.stderr or c.stdout)[-1000:])
        print("RESULT_JSON:" + json.dumps(result))
        sys.exit(0)
    psh = sh("git push origin main", check=False)
    if psh.returncode != 0:
        result["action"] = "push_failed"
        result["failures"].append("git push failed: " + (psh.stderr or psh.stdout)[-1000:])
        print("RESULT_JSON:" + json.dumps(result))
        sys.exit(0)
    result["deployNeeded"] = True
else:
    # no file changes; still deploy if live stale
    if not (live_code == 200 and live_matches):
        result["deployNeeded"] = True

result["action"] = "refreshed"
result["commit"] = sh("git rev-parse --short HEAD").stdout.strip()
result["checked_at"] = cur.get("checked_at")
result["counts"] = cnt
result["servers"] = n
result["packages"] = pkgs
result["commit_message"] = msg
result["package_bumps"] = bumps
result["retried_stale"] = retried
result["still_stale"] = still_stale

def is_top(s, prev_by):
    p = prev_by.get(s["repo"], s)
    rank = p.get("rank") or s.get("rank") or 999
    stars = p.get("stars") or s.get("stars") or 0
    return rank <= 20 or stars >= 5000

for s in newly_broken:
    result["notable"].append(f'{s["repo"]} newly Broken (previous rank {prev_by.get(s["repo"], {}).get("rank")}, {s.get("stars")} stars)')
for s in newly_archived:
    if is_top(s, prev_by):
        result["notable"].append(f'{s["repo"]} newly Archived and is a top server (previous rank {prev_by.get(s["repo"], {}).get("rank")}, {s.get("stars")} stars)')

print("RESULT_JSON:" + json.dumps(result))
