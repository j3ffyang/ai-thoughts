---
name: lan-latency-triage
description: Use when diagnosing host-to-host reachability, latency, or packet-loss faults on the LAN — "can't ping the other machine", ping times out, ARP/neigh INCOMPLETE, huge or variable LAN RTT, WiFi power save, DTIM buffering, or an intermittent drop. Encodes the differential-measurement ladder (control group, ARP layer, firewall, AP isolation, rate sweep, per-packet ping trace) that separates a layer-2 fault from a firewall from a DTIM stall. Triggers on ping, latency, packet loss, neigh, arp, INCOMPLETE, FAILED, DTIM, power save, BSSID, RSSI, unreachable, timeouts, one host can't reach another.
---

# LAN Latency & Reachability Triage

Diagnose "host A can't reach host B" when the symptom names no layer. The symptom is almost never the fault.

## About this skill

- Everything here is read-only measurement. **Never change network config to test a hypothesis** unless the user asks.
- The user is a veteran operator. Give commands and data, not tutorials.
- Report a **differential**: every measurement gets a control. One number localises nothing.

## The trap that wastes an hour

> *"I logged into the other machine and `ping 8.8.8.8` worked, so the interface is up."*

This proves the interface is up, a default route exists, and NAT works. It tests **neither LAN reachability nor link stability over time**, because it goes off-subnet via the router. It is measured on a machine that is *already up*. It cannot distinguish "my link is fine" from "my link flaps nine times a day".

Same blindness applies to `ping -c1 8.8.8.8` on the *failing* host: an interface that just dropped its DHCP lease still has a route and still pings the internet on the next association.

**Do not accept "the network is up" as an exclusion. Only an `ip neigh` state plus a control-group RTT exclude a layer.**

## Order of operations

Work the ladder top-down. Each rung rules out a layer cheaply.

### 1. Establish ground truth on both ends

```sh
ip -br addr; ip route; ip neigh
iwctl station wlan0 show      # iwd systems
cat /proc/net/wireless        # link/signal/missed beacons — works everywhere
```

`/proc/net/wireless` is the most portable tool here: `link`, `signal`, `missed beacon` counters are present regardless of manager. Noise reads `-256` on iwlwifi — that field is simply not populated, it is **not** a bad reading.

> `missed beacon` in the thousands is a smoking gun for link instability. Note the count and watch whether it climbs during the fault.

### 2. Split layer 2 from layer 3 — the single most important step

```sh
ping -c2 -W1 <target>; ip neigh show <target>
```

| `ip neigh` state | Meaning | Fault layer |
|---|---|---|
| `INCOMPLETE` | ARP sent, **no reply at all** | L2: host not on this broadcast domain, asleep/off, or that IP is wrong |
| `FAILED` | resolution gave up | same, after retries |
| `REACHABLE`/`STALE` + lladdr | MAC known | L2 fine — any remaining fault is L3/L4 or RF |

**`INCOMPLETE` is never a firewall.** A firewall drops L3 and above; it cannot stop an ARP reply. If ARP fails, stop looking at netfilter.

And note the tell: a locally-generated `Destination Host Unreachable` arriving in **~0 ms** is the *kernel's* neighbour subsystem failing, not a remote host refusing anything. It looks like a remote error and is not.

### 3. Check for a stale/wrong IP

When the target's address may have moved:

```sh
grep -oE '^[0-9.]+' ~/.ssh/known_hosts | sort -u          # addresses seen historically
grep -E '^[^#]' ~/.ssh/known_hosts | awk '{print $1}'      # compare host keys across them
```

**Two or more addresses carrying an identical host key are the same machine under different leases.** That is a DHCP address change, and it alone explains "sometimes it doesn't work".

Do **not** propose deleting `known_hosts` as a fix. `known_hosts` is read only by the SSH client, only *after* TCP connect succeeds, solely to verify the host key. `ping` never opens it. Deleting the entry changes nothing about reachability — it only forces SSH to re-trust.

### 4. Rule out the firewall without reading its rules

```sh
timeout 4 bash -c '</dev/tcp/<target>/22' && echo open || echo closed
timeout 4 bash -c 'exec 3<>/dev/tcp/<target>/22; head -1 <&3'
```

If **TCP/22 answers with an SSH banner but ICMP does not**, the firewall is filtering selectively (e.g. firewalld's `public` zone with `icmp-blocks` populated). If **both work**, no firewall is involved — stop reading rules.

Confirm against the actual zone state when in doubt:

```sh
firewall-cmd --get-active-zones
firewall-cmd --zone=public --list-all    # icmp-blocks: empty ⇒ not blocking ICMP
```

An empty `icmp-blocks` plus `target: default` means ICMP is not being dropped. Note that `firewall-cmd` needs root/polkit; without it you get `Authorization failed`, not an empty rule set — do not read that as "no rules".

### 5. Rule out AP isolation

If step 2 gave you a MAC address, the two hosts share a broadcast domain. **Client isolation is excluded.** If you never got a MAC, isolation is still live and is the top suspect — check the AP for an isolation/guest setting.

### 6. Measure against a control group — always

```sh
ping -c20 -i0.2 -W1 <gateway>
ping -c20 -i0.2 -W1 <target>
```

Interpreting the pair:

| Gateway | Target | Conclusion |
|---|---|---|
| ~2-3 ms | ~2-3 ms | both fine — you are chasing noise |
| ~2-3 ms | 100-400 ms | **fault is in the target host or its NIC, not the AP** |
| 100-400 ms | 100-400 ms | fault is upstream: AP airtime, congestion, or a relay |
| loss | loss | start at step 1 |

This single comparison is the highest-value test in the whole ladder. The gateway is one radio hop away and near-constant on a healthy segment, so it is a free control.

### 7. Rate sweep — separates timers from queues

```sh
for r in 1 0.5 0.2; do
  for h in <gateway> <target>; do
    printf '%-16s ' "$h"; ping -c20 -i$r -W1 "$h" 2>&1 \
      | grep -oE 'min/avg/max/mdev = [0-9./]+ ms|[0-9]+% packet loss'
  done
done
```

| Behaviour across rates | Cause |
|---|---|
| latency **collapses** as rate rises | power save — the NIC was asleep between packets |
| latency **flat**, tight `min` with a huge `avg`/`max` | **DTIM / off-channel buffering** (§8) |
| latency flat and **smeared** | CPU starvation or queueing on the target |
| loss grows with rate | airtime contention / buffer overflow |

> **Correction to the obvious reading:** AP-side DTIM buffering is *rate-independent* — the AP's beacon schedule does not care how fast you ping. So a flat latency across rates does **not** rule out power save. Only *receive-side, NIC-local* power save shows rate dependence. Measure the per-packet trace before concluding either way.

### 8. Per-packet trace — the decisive read

```sh
ping -D -c30 -i0.3 -W1 <target> 2>&1 \
  | grep -oE '\[[0-9.]+\].*time=[0-9.]+' \
  | sed -E 's/.*\[([0-9.]+)\].*time=([0-9.]+)/\1 \2/' \
  | awk 'NR==1{t0=$1} {printf "%+6.2fs  %7.1f ms  %s\n", $1-t0, $2, ($2<20?"FAST":"STALL")}'
```

Read the **shape**, not the average:

- **Quantised cluster** — values repeating within a few ms of one value (e.g. `304 305 304 308 304`) is a *timer grid*. CPU stalls and queueing smear across a range; a grid does not.
- **Same-timestamp bursts** — two replies stamped `+5.33s` together means packets were **buffered and flushed as a batch**. That is off-channel or asleep-then-wake behaviour, not per-packet processing.
- **Intermediate values spread between the floor and the grid** — a packet that arrived partway through a sleep window and waited out the remainder.
- **A clean low `min` alongside a huge `avg`** — some packets take a real direct path, the rest wait. This is buffering, not a slow link.

**The ~305 ms signature.** A cluster at 3 × 100 ms is DTIM period 3, the common 5 GHz value. Diagnosis: the target's NIC is in power save and the AP is buffering its traffic to the DTIM beacon. Applies equally to IPv4 and IPv6 (check the link-local `fe80::…%iface` address to prove it is not IPv4-specific) and to TCP as well as ICMP.

**This is invisible to "is the interface up" and to "can it ping the internet"** — DTIM buffering preserves the association completely. It only ever shows up as host-to-host latency.

> **Why the *initiator* never sees it.** The pinger transmits every interval, which keeps its own NIC awake, so the reply is delivered immediately — that is why the gateway measures 2.6 ms from the very host that sees 176 ms to the peer. **Only the idle responder suffers.** So this class of fault is structurally invisible to host-to-gateway and host-to-internet tests, and invisible in the initiator's own link statistics. Always measure gateway, initiator-to-peer, and peer-to-gateway together.

> **Watch for the "identical machines" trap.** When two hosts are assumed to behave alike, check the radio, not the CPU. One machine with `iwlwifi power_save=N` (driver PS off) and one with `ath10k` (no such parameter, PS genuinely on) can be indistinguishable at the OS level and behave completely differently. Verify `power_save` on **both** ends.

### 9. Confirm before fixing

Once you have a signature, verify it on the *other* host — you cannot read its power-save state from the initiating side:

```sh
iw dev <if> get power_save      # needs `iw`; iwctl has no equivalent subcommand
cat /sys/module/iwlwifi/parameters/power_save
```

## Fixes, by driver — check the chipset first

**Always identify the chipset before recommending a fix. Power-save control is per-driver and the differences will send you at the wrong target.**

```sh
lspci -nnk | grep -iA3 -E 'network|wireless'   # [vendor:device] + kernel driver
```

Do not infer the chipset from the brand. Killer Wireless is an Intel-owned brand on **Qualcomm Atheros** silicon (`168c:003e` = QCA6174, driver `ath10k_pci`); Intel's PCI vendor ID is `8086` and it binds `iwlwifi`. The kernel driver name is dispositive — `ath10k` drives only Qualcomm Atheros, `iwlwifi` only Intel.

| Driver | Persistent PS control | How |
|---|---|---|
| `iwlwifi` (Intel) | **module param** | `options iwlwifi power_save=0` in `/etc/modprobe.d/`, then `mkinitcpio -P && reboot` |
| `ath10k` / `ath10k_pci` (Qualcomm) | **none — netlink only** | `iw dev <if> set power_save off` |
| others | varies | check `modinfo -p <drv>` |

`ath10k_core` exposes only `debug_mask`, `uart_print`, `skip_otp`, `cryptmode`, `frame_mode`, `coredump_mask`, `fw_diag_log` — **no power-save knob**. Applying the `iwlwifi` fix to an ath10k host achieves nothing and looks like the fault is unfixable by config.

Verify what a driver actually supports rather than recalling it:

```sh
modinfo -p <drv> | grep -iE 'power|pwr|_ps'     # may FAIL — see the modinfo trap below
cat /sys/module/<drv>/parameters/power_save     # reliable fallback
```

### Two traps when reading PS state

1. **`iw dev <if> get power_save` reports the AP's capability, not the client's actual behaviour** — at least on `iwlwifi`. A host with `power_save` disabled in the driver can still report `Power save: on`. Compare both reads before concluding anything.
2. **`iwctl` cannot do this.** iwd 3.12 has no `powersave` command (its binary contains only the string `Powered`). `iw` is required, and `iwpmd` is not in the Arch repo index.

### Make the netlink toggle stick

It is runtime state, and iwd re-asserts PS on reassociation. Test persistence first:

```sh
iwctl station <if> disconnect; sleep 5; iwctl station <if> connect <ssid>
iw dev <if> get power_save        # still "off"?
```

If it resets, either disable PS **AP-side** (simplest, fixes every host, survives roaming, but it is router config) or re-apply it on `xps`-style fixed boxes with a systemd oneshot after each connect. Both are location-independent; neither needs a static address.

**Do not hardcode addresses as a fix** unless the user confirms the machine never roams. A static IP that travels breaks the moment the box joins a different subnet, and it does not fix latency anyway — latency and addressing are unrelated faults.

### Prove it with an on/off/on A/B

The toggle is stronger evidence than the state read: if latency does not respond to it, power save was never the cause regardless of what any setting reported. Toggle mid-capture and show a hard step in the trace.

```sh
timeout 200 ping -D -i0.3 -W1 <target> > /tmp/ps-ab.log &   # epoch-stamped
# ... on the target: sudo iw dev <if> set power_save off
# ... then back on, and capture the on/off/on step
```

## Pitfalls — real ones, from a real session

Four wrong suspects in a row on a "can't ping" report, each killed by a measurement rather than by reasoning:

1. **firewalld** — active, so it was the favourite. Ruled out by an open TCP/22 *and* empty `icmp-blocks`.
2. **AP client isolation** — plausible for "sometimes, one host, same SSID". Ruled out the moment ARP returned a MAC.
3. **Repeater/band relay** — one host sat on 5 GHz, which made a relayed path look right, and a `131 ms` floor is a textbook relay signature. Killed by `iwctl station … show` on the *second* host: same BSSID, same frequency, same channel.
4. **"The machines are identical, only the GPU differs"** — the real difference was the WiFi chipset, and the fix I reached for first (`options iwlwifi power_save=0`) would have been aimed at the wrong driver entirely.

The actual cause was power save on the remote host, which was the **first** hypothesis and the one the user's own instinct named. Cheapest check first.

Additional traps:

- **Reading `iw dev <if> get power_save` as the client's behaviour** — on `iwlwifi` it echoes the AP's capability. Cross-check `/sys/module/<drv>/parameters/power_save`.
- **Trusting `modinfo` for the running kernel.** After a `pacman -Syu` that upgrades the kernel without a reboot, `/lib/modules/` holds only the *new* version, so `modinfo -p <drv>` reports **"Module not found"** while `/sys/module/<drv>/` is fully populated. Read `/sys/module/<drv>/parameters/` instead. Confirm with `uname -r` vs `ls /lib/modules/`.
- **Inferring the chipset from the brand.** Killer Wireless is Intel-owned but Qualcomm silicon; the kernel driver name settles it.
- **`ping 8.8.8.8` as a health check** — off-subnet, via NAT. See the trap above.
- **Reading `Authorization failed` from `firewall-cmd` as an empty rule set** — it is a privilege error.
- **Reading `noise = -256` in `/proc/net/wireless` as noise** — iwlwifi does not populate it.
- **Deleting `known_hosts` entries** — irrelevant to reachability; it only re-trusts host keys.
- **Averaging instead of tracing** — the average of a bimodal 3 ms / 305 ms distribution tells you nothing about which mechanism produced it.

## Worked example

`docs/261002-xps-wifi-dtim-latency.md` — a complete run of this ladder: four wrong suspects (firewalld, AP isolation, repeater relay, "identical machines"), the quantised 305 ms trace that identified DTIM buffering, and an on/off A/B that took 209 ms → 6.3 ms (33×) in one step.
