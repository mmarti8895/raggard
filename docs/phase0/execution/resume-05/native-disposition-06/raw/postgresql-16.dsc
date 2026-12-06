-----BEGIN PGP SIGNED MESSAGE-----
Hash: SHA512

Format: 3.0 (quilt)
Source: postgresql-16
Binary: libpq-dev, libpq5, libecpg6, libecpg-dev, libecpg-compat3, libpgtypes3, postgresql-16, postgresql-client-16, postgresql-server-dev-16, postgresql-doc-16, postgresql-plperl-16, postgresql-plpython3-16, postgresql-pltcl-16
Architecture: any all
Version: 16.15-0ubuntu0.24.04.1
Maintainer: Ubuntu Developers <ubuntu-devel-discuss@lists.ubuntu.com>
Uploaders:  Martin Pitt <mpitt@debian.org>, Peter Eisentraut <petere@debian.org>, Christoph Berg <myon@debian.org>,
Homepage: http://www.postgresql.org/
Standards-Version: 4.5.0
Vcs-Browser: https://salsa.debian.org/postgresql/postgresql
Vcs-Git: https://salsa.debian.org/postgresql/postgresql.git -b 16
Testsuite: autopkgtest
Testsuite-Triggers: build-essential, debhelper, fakeroot, hunspell-en-us, iproute2, locales-all, logrotate, netcat-openbsd, perl, procps, tzdata, tzdata-legacy
Build-Depends: autoconf, bison, clang-17 [!alpha !hppa !hurd-i386 !ia64 !kfreebsd-amd64 !kfreebsd-i386 !loong64 !m68k !powerpc !riscv64 !sh4 !sparc64 !x32], debhelper-compat (= 13), dh-exec (>= 0.13~), docbook-xml, docbook-xsl (>= 1.77), dpkg-dev (>= 1.16.1~), flex, gdb <!nocheck>, gettext, libicu-dev, libio-pty-perl <!nocheck>, libipc-run-perl <!nocheck>, libkrb5-dev, libldap2-dev, liblz4-dev, libpam0g-dev | libpam-dev, libperl-dev, libreadline-dev, libselinux1-dev [linux-any], libssl-dev, libsystemd-dev [linux-any], libxml2-dev, libxml2-utils, libxslt1-dev, libzstd-dev (>= 1.4.0) <!pkg.postgresql.nozstd>, llvm-17-dev [!alpha !hppa !hurd-i386 !ia64 !kfreebsd-amd64 !kfreebsd-i386 !loong64 !m68k !powerpc !riscv64 !sh4 !sparc64 !x32], lz4 | liblz4-tool, mawk, perl (>= 5.8), pkg-config, postgresql-common (>= 252~), python3-dev, systemtap-sdt-dev, tcl-dev, tzdata <!nocheck>, tzdata-legacy <!nocheck> | tzdata (<< 2023c-8) <!nocheck>, uuid-dev, xsltproc, zlib1g-dev | libz-dev, zstd (>= 1.4.0) <!pkg.postgresql.nozstd>
Package-List:
 libecpg-compat3 deb libs optional arch=any profile=!pkg.postgresql.nolibpkgs
 libecpg-dev deb libdevel optional arch=any profile=!pkg.postgresql.nolibpkgs
 libecpg6 deb libs optional arch=any profile=!pkg.postgresql.nolibpkgs
 libpgtypes3 deb libs optional arch=any profile=!pkg.postgresql.nolibpkgs
 libpq-dev deb libdevel optional arch=any profile=!pkg.postgresql.nolibpkgs
 libpq5 deb libs optional arch=any profile=!pkg.postgresql.nolibpkgs
 postgresql-16 deb database optional arch=any
 postgresql-client-16 deb database optional arch=any
 postgresql-doc-16 deb doc optional arch=all profile=!nodoc
 postgresql-plperl-16 deb database optional arch=any
 postgresql-plpython3-16 deb database optional arch=any
 postgresql-pltcl-16 deb database optional arch=any
 postgresql-server-dev-16 deb libdevel optional arch=any
Checksums-Sha1:
 fda0cb381934e5934d6a6ae4a7d5b69db160ced4 33138496 postgresql-16_16.15.orig.tar.gz
 f6ae0d3702d837ba9aaea52aa83a167c4384c166 43720 postgresql-16_16.15-0ubuntu0.24.04.1.debian.tar.xz
Checksums-Sha256:
 4f200ca23dfb120ff9838f13ce06014aad1d3c432d16ee9f93ab2000c0eeef7b 33138496 postgresql-16_16.15.orig.tar.gz
 8a7e856540a2722259d1c43948e8d810fba8ce9bfe161fb686b537adce9be652 43720 postgresql-16_16.15-0ubuntu0.24.04.1.debian.tar.xz
Files:
 ac0e604676bda7a306f704b916a4e194 33138496 postgresql-16_16.15.orig.tar.gz
 a40727a87d14e48db59fb63ae58cf984 43720 postgresql-16_16.15-0ubuntu0.24.04.1.debian.tar.xz
Original-Maintainer: Debian PostgreSQL Maintainers <team+postgresql@tracker.debian.org>

-----BEGIN PGP SIGNATURE-----

iQIzBAEBCgAdFiEEUMSg3c8x5FLOsZtRZWnYVadEvpMFAmqFkRAACgkQZWnYVadE
vpOgPhAAu3HsJkGfjCVlC5cwDjVX9YIMxfeb3ycTwymvd0MJIbM1E9pHpuo9DI/B
4bk7RsDdKyPG1XBJB8L+YBCk+9nyE5CzINUcJZpqp2txiS+zgc9vM5yiUQ5lu0GQ
gxYy3yw/XkwWBcf9/im98Q6Ocx9mHddkXKTbypma18W0w+L3XBgXhhaOKm1o2AI2
XV1kuELhciUCEWkNyGU6lIpH0ef8ZJtkViZL7+zwaYmIl1Nqo7L9umc/cgEeOV0z
JurTwd8kxHalYpd+RYw9ZTeYkgYtgjiBJUUJRGPj0JL77TMSbJRMkW1h5lPdFKrF
zlzlJUS2qXYzP6g4DfC3VOO1ZcN5yYpMiy/KEdDHAmjy0yDaEJ/pfemSz2SQXh1U
7ZPV0FiURGOX4TVAcT6w+FYWXIpRRfo04SaUCvK6Vxs1EXc82qQU7AMllNJt53So
FS0A4BDgLNIMiymE3qyDjA7OOeokAP0e0FGFLSnKk3AGWxfWlf1YrNgDcxj00gEs
CQJcVT946sG6aTcXf3ZrhOYwKwTfpQmaVFMNUde8qr/M3SnBFCuRTVXoV0tiLsZu
jW+mkvBCChOVGJu64ZBfyfw+cNCsa+0CD/19oZtrXkqECuhz8A+/sh7DwiO2L9W5
uCjXUGQdzs5m8Mh7D5MSl1Zh2FWz6jKyI1fhE0cY4ugyimI5EzY=
=mBvr
-----END PGP SIGNATURE-----
