"""对比最新公开来源。只把已允许的官方精确主机交给 build.py。"""
import json
import re
import subprocess
from datetime import datetime, timedelta, timezone

from build import ROOT, SOURCES

V2FLY = "e94a158378ed32c15e3870bdee757fbfb4f4a62b"
HKMA = "https://www.hkma.gov.hk/eng/smart-consumers/account-opening/contact-details-of-banks/"
BRAINTREE = "https://developer.paypal.com/braintree/docs/reference/general/braintree-ip-addresses"
MARKET = "https://raw.githubusercontent.com/binance/binance-spot-api-docs/master/faqs/market_data_only.md"
ACCOUNT = "https://account.formula1.com/"
STATE = ROOT / "updates.json"
AUTO = {
    "binance": r"data-(?:api|stream)(?:-?[0-9]+|-[a-z]{2})?\.binance\.vision",
    "paypal": r"(?:api|gstatic|www)[0-9]*\.braintreegateway\.com|payments[0-9]*\.braintree-api\.com",
}
HOST = re.compile(r"(?=.{1,253}$)(?:[a-z0-9](?:[a-z0-9-]{0,61}[a-z0-9])?\.)+[a-z]{2,63}")


def fetch(url):
    print("GET", url, flush=True)
    return subprocess.check_output([
        "curl", "-q", "--proto", "=https", "-fsSL", "--max-time", "30",
        "--retry", "2", "--max-filesize", "5000000", url,
    ], encoding="utf-8")


def community(category, version):
    page = fetch(f"https://raw.githubusercontent.com/v2fly/domain-list-community/{version}/data/{category}")
    return {line.split()[0] for line in page.splitlines()
            if line.strip() and not line.lstrip().startswith("#")}


def official():
    # 数字银行表内含嵌套表格，不能在第一个闭合标签处截断。
    page = fetch(HKMA)
    banks = page[page.index("<table"):page.rindex("</table>")]
    links = set(re.findall(r"""href=["']https?://([a-z0-9.-]+)""", banks, re.I))
    # 只取生产域名代码块。沙盒、文档导航及内嵌的序列化数据不参与发布。
    blocks = re.findall(r"<pre\b[^>]*><code\b[^>]*>([^<]+)</code>", fetch(BRAINTREE))
    production, = [set(b.split()) for b in blocks if "api.braintreegateway.com" in b.split()]
    market = set(re.findall(r"(?<=\x60)([a-z0-9.-]+\.[a-z]+)(?=\x60)", fetch(MARKET)))
    login = fetch(ACCOUNT) + "\n" + fetch(ACCOUNT + "scripts/main.min.js")
    tv = fetch("https://f1tv.formula1.com/")
    hosts = set(re.findall(r"""https://([a-z0-9.-]+)(?=[:/"'])""", login + "\n" + tv))
    if "f1tv.formula1.com" not in tv or "account.formula1.com" not in login:
        raise ValueError("F1 页面缺少预期入口")
    return {"HKbank": links, "paypal": production, "binance": market, "formula1": hosts}


def compare(baseline, latest, saved):
    auto = {tag: set(items) for tag, items in saved.items()}
    review = {}
    if baseline.keys() != latest.keys():
        raise ValueError("来源缺失")
    for source, current in latest.items():
        old = set(baseline[source])
        allowed = AUTO.get(source)
        retained = auto.get(source, set())
        added, removed = current - old - retained, (old | retained) - current
        if not current or not current & old or len(added | removed) > max(3, len(old) // 4):
            raise ValueError(f"{source} 来源为空或异常变化，新增 {len(added)}，缺失 {len(removed)}")
        if any(not HOST.fullmatch(d.removeprefix("full:")) for d in current):
            raise ValueError(f"{source} 含未知格式")
        safe = {d for d in added if allowed and re.fullmatch(allowed, d)}
        if safe:
            auto[source] = retained | safe
        if added - safe or removed:
            review[source] = {"added": sorted(added - safe), "missing": sorted(removed)}
        print(f"{source}: {len(current)} 条，自动新增 {len(safe)}，待复核 {len(added - safe) + len(removed)}")
    return {"month": datetime.now(timezone(timedelta(hours=8))).strftime("%Y-%m"),
            "auto": {k: sorted(v) for k, v in auto.items()}, "review": review}


if __name__ == "__main__":
    baseline = json.loads((ROOT / "baseline.json").read_text())
    latest = official()
    for tag, (category, _) in SOURCES.items():
        key = f"v2fly/{tag}"
        baseline[key] = community(category, V2FLY)
        latest[key] = community(category, "master")
    state = compare(baseline, latest, json.loads(STATE.read_text())["auto"])
    STATE.write_text(json.dumps(state, indent=2, sort_keys=True) + "\n")
