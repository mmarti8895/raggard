from fetch_public import fetch
for cve in ['CVE-2026-8674','CVE-2026-71199','CVE-2026-84786','CVE-2025-5222','CVE-2026-76642','CVE-2026-6460']:
 if fetch('https://ubuntu.com/security/'+cve,cve+'.html'):raise SystemExit(1)
for notice in ['USN-9065-1','USN-9202-1','USN-9444-1']:
 if fetch('https://ubuntu.com/security/notices/'+notice,notice+'.html'):raise SystemExit(1)
