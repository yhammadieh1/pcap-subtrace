# pcap-subtrace

Smart telecom subscriber PCAP tracer and slicer built on `tshark`.

`pcap-subtrace` searches a `.pcap` / `.pcapng` capture by **MSISDN**, **IMSI**, or keyword (including automatic **TBCD** nibble-swapped hex encoding), automatically correlates related signaling/session packets across multiple telecom and IP protocols, and writes a clean sliced PCAP.

## Features

- **MSISDN / IMSI / TBCD matching**: Automatically searches raw ASCII/digits and TBCD-encoded hex patterns.
- **Multi-protocol transaction & session correlation**:
  - **SS7 / TCAP**: `tcap.otid` / `tcap.dtid` with transitive `tcap.tid` expansion (catches Begin/Continue/End/Abort even when OTID/DTID swap)
  - **MMSE / HTTP**: `mmse.transaction_id`, `mmse.message_id`, and `tcp.stream` expansion across WAP GW hops (includes HTTP `200 OK` / `400 Bad Request` responses)
  - **RADIUS**: `(radius.id && udp.stream)` and `radius.Acct_Session_Id`
  - **Diameter**: `diameter.Session-Id` with automatic IMSI (`diameter.User-Name`) expansion across interfaces (e.g. S6c SRI-for-SM Answer -> SGd MT-Forward-Short-Message)
  - **SIP**: `sip.Call-ID`
  - **SMPP**: `smpp.sequence_number`
  - **GTPv1 / GTPv2-C**: `gtp.teid`, `gtpv2.teid`, `gtpv2.seq`
  - **PFCP**: `pfcp.seid`
  - **S1AP**: `s1ap.MME_UE_S1AP_ID`, `s1ap.ENB_UE_S1AP_ID`
  - **SCCP**: `sccp.slr` / `sccp.dlr`
  - **DNS / RTP**: `(dns.id && udp.stream/tcp.stream)`, `rtp.ssrc`
  - **Fallback**: `frame.number` for any other protocol whose packets match the seed query
- **Output protocol filtering (`-p` / `--protocols`)**: Restrict the output PCAP to specific Wireshark protocols (e.g. `mmse,http,radius`).
- **Time-window filtering (`--from` / `--to`)**: Supports Unix epoch or `YYYY-MM-DD HH:MM:SS` timestamps.
- **TCP noise removal (`--exclude-tcp-flags`)**: Appends `!tcp.analysis.flags`.
- **Saved multipath PCAP discovery (`--add-path`, `--path`, `-R`/`--recursive`, `--date`)**: Store multiple input PCAP directories and automatically find the capture whose modification time (`mtime >= date`) is nearest to the last message date.
- **Compressed archive support (`.gz`, `.tar.gz`, `.tgz`)**: Automatically stream-decompresses `.pcap.gz`/`.pcapng.gz` and extracts the nearest matching PCAP from `.tar.gz`/`.tgz` archives into a temporary workspace without modifying the originals.
- **Dry-run mode (`--dry-run`)**: Prints the generated Wireshark display filter without writing an output file.
- **Broad compatibility**: Python 3.6+ and `tshark` 2.6+ (works out of the box on RHEL/Rocky/AlmaLinux 8 & 9, Ubuntu/Debian, and Windows).

## Requirements

- Python 3.6+
- `tshark`:
  - **RHEL / Rocky / AlmaLinux**: `wireshark-cli`
  - **Ubuntu / Debian**: `tshark`
  - **Windows**: Wireshark (auto-detected in `PATH` or `C:\Program Files\Wireshark\tshark.exe`)

## Installation

### RHEL / Rocky / AlmaLinux (EL8 & EL9)
```bash
sudo dnf install -y wireshark-cli python3
sudo install -m 0755 pcap-subtrace /usr/sbin/pcap-subtrace
```

### Ubuntu / Debian
```bash
sudo apt update && sudo apt install -y tshark python3
sudo install -m 0755 pcap-subtrace /usr/local/bin/pcap-subtrace
```

### Windows (PowerShell / CMD)
1. Install **Python 3.6+** and **Wireshark**.
2. Run directly with Python:
```powershell
python pcap-subtrace -i capture.pcap -q 123456789012 -o subscriber.pcap
```

## Usage Examples

```bash
# Trace MSISDN / IMSI with full multi-protocol correlation
pcap-subtrace -i capture.pcap -q 123456789012 -o 123456789012.pcap

# Trace both MSISDN and IMSI at the same time (repeatable -q or comma-separated)
pcap-subtrace -i capture.pcap -q 123456789012 -q 001010123456789 -o subscriber.pcap
pcap-subtrace -i capture.pcap -q 123456789012,001010123456789 -o subscriber.pcap

# Trace MMS subscriber and keep only MMSE, HTTP, and RADIUS in the output
pcap-subtrace -i capture.pcap -q 123456789012 -p mmse,http,radius -o mms_sub.pcap

# Trace with date/time window and exclude TCP analysis flags
pcap-subtrace -i capture.pcap -q 123456789012 \
  --from "2026-12-10 14:00:00" --to "2026-12-10 14:15:00" \
  --exclude-tcp-flags

# Dry run (print generated Wireshark display filter only)
pcap-subtrace -i capture.pcap -q 123456789012 --dry-run

# Save multiple input PCAP directories for future runs
pcap-subtrace --add-path /var/log/traces/smsc --add-path /var/log/traces/diameter
pcap-subtrace --list-paths

# Auto-discover nearest PCAP (mtime >= last message date) across saved paths (recursively)
pcap-subtrace --date "2026-12-15 15:56:23" -q 123456789012 -R

# Interactive auto-discovery (prompts for date and MSISDN/IMSI)
pcap-subtrace

# Slice directly from a compressed .gz or .tar.gz archive
pcap-subtrace -i capture_20261215.tar.gz --date "2026-12-15 15:56:23" -q 123456789012
```

## Building RPM Packages

See the step-by-step guides:
- [EL8 RPM Build Guide (RHEL 8 / Rocky 8 / AlmaLinux 8)](docs/el8-rpm.md)
- [EL9 RPM Build Guide (RHEL 9 / Rocky 9 / AlmaLinux 9)](docs/el9-rpm.md)

Quick build from this repository:

```bash
sudo dnf install -y rpm-build
mkdir -p ~/rpmbuild/{BUILD,RPMS,SOURCES,SPECS,SRPMS}
cp pcap-subtrace ~/rpmbuild/SOURCES/
cp pcap-subtrace.spec ~/rpmbuild/SPECS/
rpmbuild -bb ~/rpmbuild/SPECS/pcap-subtrace.spec
```

## License

[MIT](LICENSE)
