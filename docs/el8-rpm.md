# Building `pcap-subtrace` RPM for EL8 (RHEL 8 / Rocky 8 / AlmaLinux 8)

This guide walks through packaging `pcap-subtrace` as an `el8.noarch.rpm` for EL8 systems (Python 3.6+ / tshark 2.6+ compatible).

---

## 1. Install `rpm-build` on the EL8 Build Machine

```bash
sudo dnf install -y rpm-build
```

---

## 2. Create the `rpmbuild` Workspace and Copy Files

```bash
mkdir -p ~/rpmbuild/{BUILD,RPMS,SOURCES,SPECS,SRPMS}
cp pcap-subtrace ~/rpmbuild/SOURCES/
cp pcap-subtrace.spec ~/rpmbuild/SPECS/
```

> [!NOTE]
> `pcap-subtrace` uses `#!/usr/bin/python3` instead of `#!/usr/bin/env python3` so RHEL 8's `brp-mangle-shebangs` RPM build check passes without errors.

---

## 3. Build and Verify the EL8 RPM

```bash
rpmbuild -bb ~/rpmbuild/SPECS/pcap-subtrace.spec
```

The output file will be:
```text
~/rpmbuild/RPMS/noarch/pcap-subtrace-1.0.1-1.el8.noarch.rpm
```

Verify metadata, contents, and dependencies:
```bash
rpm -qip ~/rpmbuild/RPMS/noarch/pcap-subtrace-1.0.1-1.el8.noarch.rpm
rpm -qlp ~/rpmbuild/RPMS/noarch/pcap-subtrace-1.0.1-1.el8.noarch.rpm
rpm -qpR ~/rpmbuild/RPMS/noarch/pcap-subtrace-1.0.1-1.el8.noarch.rpm
```

---

## 4. Install on Target Servers

### Online (repos enabled)
```bash
sudo dnf install -y ~/rpmbuild/RPMS/noarch/pcap-subtrace-1.0.1-1.el8.noarch.rpm
```

### Offline / Air-Gapped
If `wireshark-cli` is already installed:
```bash
sudo dnf install -y --disablerepo="*" ./pcap-subtrace-1.0.1-1.el8.noarch.rpm
```
Or install together with `wireshark-cli` and its dependencies in one command:
```bash
sudo dnf install -y --disablerepo="*" ./pcap-subtrace-1.0.1-1.el8.noarch.rpm ./wireshark-cli-*.rpm ./libsmi-*.rpm
```
