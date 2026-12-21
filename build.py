"""用已审核的上游版本生成 Surge 与 sing-box 规则。"""
import json
import re
import subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parent
V2FLY = "e94a158378ed32c15e3870bdee757fbfb4f4a62b"
BINANCE = "bbc11e79619c2f8e864e20f03222d67992ebcce2"

# 上游分类和审核通过的后缀。保留地区边界，不引入关键词或共享服务。
SOURCES = {
    "binance": ("binance", {
        "binance.com", "binance.cloud", "binance.me", "binancecnt.com",
        "binanceapi.com", "bnbstatic.com", "bntrace.com", "bscdnweb.com",
    }),
    "paypal": ("paypal", {
        "paypal.com", "paypalobjects.com", "paypal.me", "paypal.com.hk",
        "paypal.hk", "paypal.com.cn", "paypal.com.sg", "paypal.jp",
        "paypal.ca", "paypal.us", "paypalinc.com",
    }),
    "bochk": ("boc", {"bochk.com"}),
    "hsbc_hk": ("hsbc", {"hsbc.com.hk"}),
}


def fetch(path):
    return subprocess.check_output([
        "curl", "--proto", "=https", "-fsSL", "--max-time", "30", "--retry", "2",
        "https://raw.githubusercontent.com/" + path,
    ], encoding="utf-8")


def collect():
    data = {}
    for tag, (category, approved) in SOURCES.items():
        raw = fetch(f"v2fly/domain-list-community/{V2FLY}/data/{category}")
        domains = {line.split()[0] for line in raw.splitlines()
                   if line.strip() and not line.lstrip().startswith("#")}
        if approved - domains:
            raise ValueError(f"{tag} 上游缺失 {sorted(approved - domains)}")
        data[tag] = {"domain_suffix": sorted(domains & approved)}

    doc = fetch(f"binance/binance-spot-api-docs/{BINANCE}/faqs/market_data_only.md")
    hosts = set(re.findall(r"`(data-[a-z-]+\.binance\.vision)`", doc))
    if hosts != {"data-api.binance.vision", "data-stream.binance.vision"}:
        raise ValueError(f"请复核币安公开行情主机名 {sorted(hosts)}")
    data["binance"]["domain"] = sorted(hosts)
    return data


if __name__ == "__main__":
    for tag, rule in collect().items():
        surge = ROOT / "Surge" / f"{tag}.list"
        sing = ROOT / "sing-box" / f"{tag}.json"
        surge.parent.mkdir(exist_ok=True)
        sing.parent.mkdir(exist_ok=True)
        surge.write_text("".join(f"{key.upper().replace('_', '-')},{host}\n"
                                 for key, hosts in rule.items() for host in hosts))
        sing.write_text(json.dumps({"version": 2, "rules": [rule]}, indent=2) + "\n")
        print(tag, sum(map(len, rule.values())))
