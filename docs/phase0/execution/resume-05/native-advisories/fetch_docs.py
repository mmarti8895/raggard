from fetch_public import fetch
urls=[
 ('https://documentation.ubuntu.com/security/security-updates/oval/','ubuntu-oval-docs.html'),
 ('https://documentation.ubuntu.com/security/security-updates/osv/','ubuntu-osv-docs.html'),
 ('https://documentation.ubuntu.com/security/security-features/vex-sbom/','ubuntu-vex-scope.html'),
 ('https://raw.githubusercontent.com/OVALProject/Language/master/schemas/oval-common-schema.xsd','oval-common-schema.xsd')]
for url,label in urls:
 if fetch(url,label):raise SystemExit(1)
