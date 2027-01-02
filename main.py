"""地域ごとの指標を作る。

元は Queria の公開データセット（reinfolib・e_stat・japan_address_code・nlftp・poi・plateau）で、取得はしない。dbt だけを回す。
"""

import logging
import os
import re
from pathlib import Path
from urllib.request import Request, urlopen

from dbt.cli.main import dbtRunner

# dbt を読み込むとルートロガーが先に設定されるので、force で上書きする
logging.basicConfig(level=logging.INFO, format="%(message)s", force=True)


UPSTREAM = re.compile(r"(https://data\.queria\.io/datasets/queria/\w+/)\{\{ env_var\('(\w+)'")


def published_version(repository):
    """公開中のバージョンのフォルダ (versions/<ID>/)。"""
    request = Request(f"{repository}refs/heads/main", headers={"User-Agent": os.environ.get("QUERIA_USER_AGENT") or "queria-build"})
    with urlopen(request, timeout=60) as response:
        return f"versions/{response.read().decode().strip()}/"


def main():
    # 読むバージョンを始めに固定し、途中で上流が公開し直されても同じものを読む
    if not os.environ.get("UPSTREAM_CATALOGS"):
        os.environ.update({name: published_version(url) for url, name in UPSTREAM.findall(Path("profiles.yml").read_text())})
    dbt = dbtRunner()
    for args in (["deps"], ["run"], ["docs", "generate"]):
        if not dbt.invoke(args).success:
            raise SystemExit(f"dbt {args[0]} failed")


if __name__ == "__main__":
    main()
