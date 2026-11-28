#!/usr/bin/env python3
"""Estimate per-package last use on Arch Linux from file access times.

Read-only. pacman records install/upgrade/remove only, never execution, so the
only retroactive evidence is atime. A package is a "never read" candidate when
no file it owns has an atime later than that file's ctime (its install time).

Usage:
    ./pkg_usage_audit.py [--min-age-days N] [--tolerance S] [--show-used N]
"""

import argparse
import collections
import datetime
import os
import re
import subprocess
import sys

DOC_PREFIXES = ('/usr/share/doc', '/usr/share/man', '/usr/share/info',
                '/usr/share/locale', '/usr/share/help', '/var/')
UNIT_SUFFIXES = ('.service', '.socket', '.timer', '.path')
VER_RE = re.compile(r'[<>=]+.*$')
NOW = datetime.datetime.now().timestamp()


def run(*cmd):
    return subprocess.run(cmd, capture_output=True, text=True).stdout


def mount_options(path):
    out = run('findmnt', '-no', 'OPTIONS', '-T', path).strip()
    return out.split(',') if out else []


def check_atime():
    for target in ('/usr', '/'):
        opts = mount_options(target)
        if not opts:
            continue
        if 'noatime' in opts:
            sys.exit(f"ERROR: {target} is mounted noatime. atime carries no "
                     f"usage evidence. Remount with relatime before using this tool.")
        if 'lazytime' in opts:
            print(f"WARNING: {target} uses lazytime. atime is flushed lazily "
                  f"and can lag behind real use.", file=sys.stderr)
        return opts
    sys.exit("ERROR: cannot read mount options.")


def load_files():
    """file path -> package name, plus the set of packages that ship a unit."""
    files, unit_owner = collections.OrderedDict(), set()
    for line in run('pacman', '-Ql').splitlines():
        if not line or line.endswith('/'):
            continue
        pkg, path = line.split(maxsplit=1)
        files[path] = pkg
        if path.endswith(UNIT_SUFFIXES):
            unit_owner.add(pkg)
    return files, unit_owner


def scan(files):
    """package -> [n_files, max(atime - ctime), max(atime)]"""
    per = collections.defaultdict(lambda: [0, -1e18, None])
    for path, pkg in files.items():
        if path.startswith(DOC_PREFIXES):
            continue
        try:
            st = os.stat(path, follow_symlinks=False)
        except OSError:
            continue
        if not os.path.isfile(path) or os.path.islink(path):
            continue
        e = per[pkg]
        e[0] += 1
        e[1] = max(e[1], st.st_atime - st.st_ctime)   # per-file delta, not max(aggregate)
        e[2] = st.st_atime if e[2] is None else max(e[2], st.st_atime)
    return per


def load_pacman_log():
    """package -> date of its last install/upgrade transaction."""
    last = {}
    try:
        fh = open('/var/log/pacman.log', errors='replace')
    except OSError:
        return last
    pat = re.compile(r'\[([^\]]+)\] \[(?:PACMAN|ALPM)\] '
                     r'(installed|upgraded|reinstalled|downgraded) ([^ ]+)')
    for line in fh:
        m = pat.match(line)
        if m:
            last[m.group(3)] = m.group(1)
    return last


def load_info():
    """package -> selected pacman -Qi fields."""
    info = {}
    for blk in run('pacman', '-Qi').split('\n\n'):
        d = {}
        for line in blk.splitlines():
            if ' : ' in line:
                key, val = line.split(' : ', 1)
                d[key.strip()] = val.strip()
        if d.get('Name'):
            info[d['Name']] = d
    return info


def dep_names(info, pkg):
    raw = info.get(pkg, {}).get('Depends On', 'None')
    if raw in ('None', ''):
        return []
    return [VER_RE.sub('', d) for d in raw.split()]


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--min-age-days', type=float, default=30,
                    help='Age of the last package event below which atime is '
                         'considered reliable (default 30)')
    ap.add_argument('--tolerance', type=float, default=60,
                    help='Seconds of atime-ctime slack treated as install-time '
                         'touch, not a read (default 60)')
    ap.add_argument('--show-used', type=int, default=10,
                    help='How many most-recently-used packages to print')
    args = ap.parse_args()

    opts = check_atime()
    print(f"mount: {','.join(opts)}")

    files, unit_owner = load_files()
    per = scan(files)
    info = load_info()
    last_ev = load_pacman_log()

    rows = []
    for pkg, (n, delta, at) in per.items():
        ev = last_ev.get(pkg, '')
        try:
            age = (NOW - datetime.datetime.strptime(ev[:10], '%Y-%m-%d')
                   .timestamp()) / 86400
        except ValueError:
            age = 0.0                       # unknown -> treat as recent
        rows.append(dict(
            pkg=pkg, n=n, delta=delta, at=at, age=age, ev=ev[:10],
            reason='EXP' if info.get(pkg, {}).get('Install Reason', '')
            .startswith('Explicit') else 'dep',
            rev=info.get(pkg, {}).get('Required By', 'None'),
            unit=pkg in unit_owner, silent_deps=[]))

    used = [r for r in rows if r['delta'] >= args.tolerance]
    candidates = [r for r in rows if r['delta'] < args.tolerance]

    # A silent dependency testifies that its parent was never run, even when the
    # parent's own atime was reset by an upgrade.
    by_pkg = {r['pkg']: r for r in rows}
    for r in candidates:
        r['silent_deps'] = [d for d in dep_names(info, r['pkg'])
                            if d in by_pkg and by_pkg[d]['delta'] < args.tolerance]

    strong = [r for r in candidates if r['age'] >= args.min_age_days and not r['unit']]
    weak = [r for r in candidates if r not in strong]
    strong.sort(key=lambda r: (r['reason'], r['pkg']))

    print(f"packages={len(rows)}  used={len(used)}  "
          f"no-read-after-install={len(candidates)}  "
          f"strong={len(strong)}  weak={len(weak)}\n")

    print("== STRONG: no file read since install, last package event "
          f">= {args.min_age_days:g}d ago ==")
    print(f"{'R':3s} {'package':30s} {'files':>5s} {'last event':>10s}  required-by")
    for r in strong:
        print(f"{r['reason']:3s} {r['pkg']:30s} {r['n']:5d} {r['ev']:>10s}  "
              f"{r['rev'][:44]}")

    print("\n== WEAK: inconclusive — atime reset by a recent upgrade, or the "
          "package ships a sandboxed unit ==")
    for r in sorted(weak, key=lambda r: r['pkg']):
        why = 'unit' if r['unit'] else f"upgraded {r['ev']}"
        wit = f"  silent deps: {','.join(r['silent_deps'])}" if r['silent_deps'] else ''
        print(f"{r['reason']:3s} {r['pkg']:30s} {r['n']:5d}  {why}{wit}")

    if args.show_used:
        print(f"\n== USED — {args.show_used} most recent ==")
        for r in sorted(used, key=lambda r: r['at'])[-args.show_used:]:
            ts = datetime.datetime.fromtimestamp(r['at'])
            print(f"  {r['pkg']:30s} last read {ts:%Y-%m-%d %H:%M}")


if __name__ == '__main__':
    main()
