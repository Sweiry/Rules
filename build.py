"""用已审核的上游版本生成 Surge 与 sing-box 规则。"""
import json
import re
import subprocess
from pathlib import Path
from urllib.parse import urlsplit

ROOT = Path(__file__).resolve().parent
V2FLY = "e94a158378ed32c15e3870bdee757fbfb4f4a62b"
BINANCE = "bbc11e79619c2f8e864e20f03222d67992ebcce2"
HKMA = "https://www.hkma.gov.hk/eng/smart-consumers/account-opening/contact-details-of-banks/"

# 上游分类和审核通过的后缀。保留地区边界，不引入关键词或共享平台后缀。
SOURCES = {
    "formula1": ("formula1", {"formula1.com", "f1.com", "f1tv.com"}),
    "binance": ("binance", {
        "binance.com", "binance.cloud", "binance.me", "binancecnt.com",
        "binanceapi.com", "bnbstatic.com", "bntrace.com", "bscdnweb.com",
        "binance.info", "binance.net", "bnappweb.black", "bsappapi.cc",
        "bsappapi.com", "nftstatic.com",
    }),
    "paypal": ("paypal", {
        "paypal.com", "paypalobjects.com", "paypal.me", "paypal.com.hk",
        "paypal.hk", "paypal.com.cn", "paypal.com.sg", "paypal.jp",
        "paypal.ca", "paypal.us", "paypalinc.com",
    }),
}

# 金管局开户页，按机构排列。渣打和众安使用集团域名，单独限定范围。
HKMA_SUFFIXES = {
    "bochk.com", "bankcomm.com.hk", "hk.bankcomm.com", "hkbea.com",
    "cncbinternational.com", "asia.ccb.com", "chiyubank.com", "chbank.com",
    "citibank.com.hk", "cmbwinglungbank.com", "dahsing.com", "dbs.com.hk",
    "fubonbank.com.hk", "hangseng.com", "hsbc.com.hk", "icbcasia.com",
    "ncb.com.hk", "ncbinfo.com", "ocbc.com.hk", "publicbank.com.hk", "shacombank.com.hk",
    "antbank.hk", "elebank.com", "fusionbank.com", "livibank.com", "mox.com",
    "paob.com.hk", "pingandb.com", "welab.bank", "bank.za.group",
}
HKMA_HOSTS = {"www.sc.com", "av.sc.com", "www.hkbea-cyberbanking.com"}


def hk_banks():
    page = fetch(HKMA)
    hosts = {urlsplit(url).hostname for url in re.findall(r"""href=["'](https?://[^"']+)""", page, re.I)}
    missing = (HKMA_HOSTS - hosts) | {
        d for d in HKMA_SUFFIXES if not any(h and (h == d or h.endswith("." + d)) for h in hosts)
    }
    if missing:
        raise ValueError(f"请复核金管局链接变化 {sorted(missing)}")

    # 网银、移动端及机构专用资源。共享平台只匹配已核对的主机名。
    suffixes = HKMA_SUFFIXES | {
        "hk.dbs.com", "hk.standardchartered.com", "hangsengbank.com.hk",
        "icbc-asia.icbc.com.cn", "myebankasia.icbc.com.cn", "vam-hk.cloud1.vv1865.com",
    }
    exact = HKMA_HOSTS | {
        "retail.sc.com", "s2b.standardchartered.com",
        "mobilehk.icbc.com.cn", "corpebankasia.icbc.com.cn",
        "bochk01.etnet.com.hk", "bochk02.etnet.com.hk", "bochkapp01.etnet.com.hk",
        "bochk.yundzh.com", "hsbc.edge.sdk.awswaf.com", "sts-aad.auth.hsbc.com",
        "log-58144bf0.we-stats.com", "antbank-cdn.marmot-cloud.com",
        "ant-hkbank-linkd.cn-hongkong.log.aliyuncs.com", "ncb-edu.archforce.cn",
        "business-internet-banking.za.group", "bank-invest.za.group", "cdn.za.group",
        "xman-xflow-sdk.za.group", "wbs.za.group", "cdn.zaticdn.com", "alicdn.zaticdn.com",
    }
    return {"domain_suffix": sorted(suffixes), "domain": sorted(exact)}


def fetch(url):
    return subprocess.check_output([
        "curl", "--proto", "=https", "-fsSL", "--max-time", "30", "--retry", "2",
        url,
    ], encoding="utf-8")


def collect():
    raw_base = "https://raw.githubusercontent.com/"
    data = {"HKbank": hk_banks()}
    for tag, (category, approved) in SOURCES.items():
        raw = fetch(f"{raw_base}v2fly/domain-list-community/{V2FLY}/data/{category}")
        domains = {line.split()[0] for line in raw.splitlines()
                   if line.strip() and not line.lstrip().startswith("#")}
        if approved - domains:
            raise ValueError(f"{tag} 上游缺失 {sorted(approved - domains)}")
        data[tag] = {"domain_suffix": sorted(domains & approved)}

    # F1 TV 直播 CDN 及 F1 登录页引用的身份服务，仅匹配完整主机名。
    data["formula1"]["domain"] = sorted({
        "f1prodlive.akamaized.net", "f1-api-cdn.opin.media", "jssdk.opin.media",
        "assets.pingone.eu", "orchestrate-api.pingone.eu",
    })

    doc = fetch(f"{raw_base}binance/binance-spot-api-docs/{BINANCE}/faqs/market_data_only.md")
    hosts = set(re.findall(r"`(data-[a-z-]+\.binance\.vision)`", doc))
    if hosts != {"data-api.binance.vision", "data-stream.binance.vision"}:
        raise ValueError(f"请复核币安公开行情主机名 {sorted(hosts)}")
    data["binance"]["domain"] = sorted(hosts | {"data.binance.vision"})
    # FraudNet 的 c.paypal.com 已由主域覆盖。Braintree 只选生产主机。
    data["paypal"]["domain"] = sorted({
        "api.braintreegateway.com", "assets.braintreegateway.com", "js.braintreegateway.com",
        "client-analytics.braintreegateway.com", "gstatic.braintreegateway.com",
        "www.braintreegateway.com", "payments.braintree-api.com",
    })
    # 旧地址只覆盖原银行，避免旧订阅自动扩大到全部银行。
    for tag, suffix in (("bochk", "bochk.com"), ("hsbc_hk", "hsbc.com.hk")):
        data[tag] = {"domain_suffix": [suffix]}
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
