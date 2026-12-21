"""离线检查两种订阅的一致性、业务覆盖和共享域名边界。"""
import json
import subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parent
CASES = {
    "formula1": """
        formula1.com www.f1.com f1tv.com f1tv.formula1.com account.formula1.com
        api.formula1.com id.formula1.com consent.formula1.com static.formula1.com
        ott.formula1.com media.formula1.com livetiming.formula1.com
        f1tv-cdn-cent-live.formula1.com f1prodlive.akamaized.net
        f1-api-cdn.opin.media jssdk.opin.media assets.pingone.eu orchestrate-api.pingone.eu
    """,
    "HKbank": """
        transaction.bochk.com retailbank.hsbc.com.hk www.hangseng.com retail.sc.com
        mobilehk.icbc.com.cn online.hkbea.com internet-banking.hk.dbs.com
        www.citibank.com.hk online.asia.ccb.com eb.hk.bankcomm.com
        www.cncbinternational.com www.cmbwinglungbank.com www.dahsing.com
        www.ncb.com.hk www.ocbc.com.hk www.fubonbank.com.hk www.chiyubank.com
        www.chbank.com www.shacombank.com.hk www.publicbank.com.hk
        www.antbank.hk www.elebank.com www.fusionbank.com www.livibank.com
        mox.com www.paob.com.hk www.welab.bank bank.za.group
        hsbc.edge.sdk.awswaf.com sts-aad.auth.hsbc.com
        eapi.preferences.prod.ap-east-1.vam-hk.cloud1.vv1865.com
        xman-xflow-sdk.za.group bochkapp01.etnet.com.hk
    """,
    "paypal": """
        www.paypal.com c.paypal.com www.paypalobjects.com
        js.braintreegateway.com payments.braintree-api.com
    """,
    "binance": """
        accounts.binance.com api.binance.com www.bnbstatic.com
        data-api.binance.vision data-stream.binance.vision bsappapi.com
    """,
    None: """
        unrelated-formula1.example notformula1.com f1tv.formula1.com.invalid
        other.akamaized.net x.f1prodlive.akamaized.net other.cloudfront.net
        other.opin.media other.pingone.eu vod.cdn.tiled.media
        notbochk.com hsbc.com.hk.invalid www.hsbc.co.uk www.hsbc.com www.icbc.com.cn
        www.dbs.com www.ccb.com www.etnet.com.hk unrelated-paypal.example
        other.edge.sdk.awswaf.com other.online-metrix.net www.recaptcha.net
        other.we-stats.com other.braintreegateway.com x.data-api.binance.vision
    """,
}


def check(tag):
    source = ROOT / "sing-box" / f"{tag}.json"
    rule, = json.loads(source.read_text())["rules"]
    lines = (ROOT / "Surge" / f"{tag}.list").read_text().splitlines()
    expected = {f"{key.upper().replace('_', '-')},{host}"
                for key, hosts in rule.items() for host in hosts}
    if set(lines) != expected or len(lines) != len(expected):
        raise ValueError(f"{tag} 两端不一致或存在重复项")
    if tag in CASES:
        for owner, hosts in CASES.items():
            for host in hosts.split():
                log = subprocess.check_output(
                    ["sing-box", "rule-set", "match", source, host], stderr=subprocess.STDOUT)
                if (b"match rules." in log) != (owner == tag):
                    raise ValueError(f"{tag} 匹配异常 {host}")
    print(tag, len(lines), "OK")


if __name__ == "__main__":
    for name in ("formula1", "HKbank", "paypal", "binance", "bochk", "hsbc_hk"):
        check(name)
