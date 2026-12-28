#!/usr/bin/env python3
"""Preserve loopback-only cleartext; add a verified public TLS root only for explicitly scoped official REN, 5TV and U-TV hosts."""
from pathlib import Path
import hashlib
import ssl
import re
import xml.etree.ElementTree as ET

root = Path("rufilm-tv-2.9/app/src/main")
manifest = root / "AndroidManifest.xml"
resource = root / "res/xml/rufilm_network_security_config.xml"
# Public GlobalSign Root R46, verified against Mozilla/CCADB:
# https://bugzilla.mozilla.org/show_bug.cgi?id=1693173
# https://support.globalsign.com/ca-certificates/root-certificates/globalsign-root-certificates
pem = (Path(__file__).resolve().parent / "globalsign_root_r46.pem").read_text(encoding="ascii")
expected = "4fa3126d8d3a11d1c4855a4f807cbad6cf919d3a5a88b03bea2c6372d93c40c9"
if pem.count("-----BEGIN CERTIFICATE-----") != 1 or pem.count("-----END CERTIFICATE-----") != 1:
    raise SystemExit("Expected exactly one public CA certificate")
if hashlib.sha256(ssl.PEM_cert_to_DER_cert(pem)).hexdigest() != expected:
    raise SystemExit("GlobalSign Root R46 fingerprint mismatch")
raw = root / "res/raw/globalsign_root_r46.pem"
raw.parent.mkdir(parents=True, exist_ok=True)
raw.write_text(pem, encoding="ascii")

text = manifest.read_text(encoding="utf-8")
match = re.search(r"<application\b[^>]*>", text, re.DOTALL)
if not match:
    raise SystemExit("AndroidManifest.xml has no application element")
tag = match.group(0)

def set_attr(tag, name, value):
    pattern = r"\b" + re.escape(name) + r"\s*=\s*(" + '"' + r'[^"]*' + '"' + r"|" + "'" + r"[^']*" + "'" + ")"
    if re.search(pattern, tag):
        return re.sub(pattern, lambda _: name + '="' + value + '"', tag, count=1)
    return tag[:-1] + ' ' + name + '="' + value + '">'

tag = set_attr(tag, "android:networkSecurityConfig", "@xml/rufilm_network_security_config")
tag = set_attr(tag, "android:usesCleartextTraffic", "false")
text = text[:match.start()] + tag + text[match.end():]
manifest.write_text(text, encoding="utf-8")

resource.parent.mkdir(parents=True, exist_ok=True)
resource.write_text("""<?xml version="1.0" encoding="utf-8"?>
<network-security-config>
    <base-config cleartextTrafficPermitted="false" />
    <domain-config cleartextTrafficPermitted="false">
        <domain includeSubdomains="false">ren.tv</domain>
        <domain includeSubdomains="false">www.5-tv.ru</domain>
        <domain includeSubdomains="false">media-cdn.5-tv.ru</domain>
        <domain includeSubdomains="false">www.u-tv.ru</domain>
        <domain includeSubdomains="false">media.u-tv.ru</domain>
        <trust-anchors>
            <certificates src="system" />
            <certificates src="@raw/globalsign_root_r46" />
        </trust-anchors>
    </domain-config>
    <domain-config cleartextTrafficPermitted="true">
        <domain includeSubdomains="false">localhost</domain>
        <domain includeSubdomains="false">127.0.0.1</domain>
    </domain-config>
</network-security-config>
""", encoding="utf-8")

ET.parse(manifest)
config = ET.parse(resource).getroot()
scoped = config.findall("domain-config")
assert len(scoped) == 2
assert scoped[0].attrib == {"cleartextTrafficPermitted": "false"}
assert [(x.text, x.attrib) for x in scoped[0].findall("domain")] == [("ren.tv", {"includeSubdomains": "false"}), ("www.5-tv.ru", {"includeSubdomains": "false"}), ("media-cdn.5-tv.ru", {"includeSubdomains": "false"}), ("www.u-tv.ru", {"includeSubdomains": "false"}), ("media.u-tv.ru", {"includeSubdomains": "false"})]
assert [x.get("src") for x in scoped[0].findall("trust-anchors/certificates")] == ["system", "@raw/globalsign_root_r46"]
assert config.find("base-config").attrib == {"cleartextTrafficPermitted": "false"}
assert scoped[1].attrib == {"cleartextTrafficPermitted": "true"}
assert [(x.text, x.attrib) for x in scoped[1].findall("domain")] == [("localhost", {"includeSubdomains": "false"}), ("127.0.0.1", {"includeSubdomains": "false"})]
assert scoped[1].find("trust-anchors") is None
assert len(config.findall(".//trust-anchors")) == 1
assert 'android:networkSecurityConfig="@xml/rufilm_network_security_config"' in manifest.read_text(encoding="utf-8")
print("Network security: verified R46 root for scoped REN, 5TV and U-TV hosts only; cleartext remains loopback only.")
