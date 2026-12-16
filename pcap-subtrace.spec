Name:           pcap-subtrace
Version:        1.0.3
Release:        1%{?dist}
Summary:        Smart telecom subscriber PCAP tracer and slicer using tshark
License:        MIT
BuildArch:      noarch

Source0:        pcap-subtrace

Requires:       python3
Requires:       wireshark-cli

%description
CLI tool for tracing and slicing PCAP/PCAPNG files by MSISDN, IMSI, TBCD,
date/time range, protocol filter, transitive TCAP TID expansion, MMSE/HTTP/RADIUS,
GTPv1/GTPv2, PFCP, S1AP, SCCP, SMPP, Diameter, SIP, DNS, RTP, and !tcp.analysis.flags.

%install
rm -rf %{buildroot}
mkdir -p %{buildroot}/usr/sbin
install -m 0755 %{SOURCE0} %{buildroot}/usr/sbin/pcap-subtrace

%files
/usr/sbin/pcap-subtrace

%changelog
* Wed Dec 16 2026 Support <support@localhost> - 1.0.3-1
- Stored Input PCAP Paths + Multipath Search & Nearest-Date Auto-Discovery + Safe .gz & .tar.gz / .tgz Decompression

* Tue Dec 15 2026 Support <support@localhost> - 1.0.2-1
- Add Diameter End-to-End Identifier correlation and RPM release automation

* Sun Dec 13 2026 Support <support@localhost> - 1.0.1-1
- Add multi-query (-q repeatable / comma-separated) and Diameter S6c-to-SGd IMSI correlation

* Sun Dec 13 2026 Support <support@localhost> - 1.0.0-1
- Initial release of pcap-subtrace
