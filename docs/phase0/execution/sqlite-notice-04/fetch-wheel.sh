#!/bin/sh
set -eu
curl --fail --location --proto =https --tlsv1.2 --connect-timeout 10 --max-time 45 --max-filesize 200000 --output /tmp/raggard-sqlite-notice-04/verification/artifacts/wheels/sqlite_vec-0.1.9-py3-none-manylinux_2_17_x86_64.manylinux2014_x86_64.manylinux1_x86_64.whl https://files.pythonhosted.org/packages/6f/ad/6afd073b0f817b3e03f9e37ad626ae341805891f23c74b5292818f49ac63/sqlite_vec-0.1.9-py3-none-manylinux_2_17_x86_64.manylinux2014_x86_64.manylinux1_x86_64.whl
