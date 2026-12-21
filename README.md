# Rules

供 Surge 和 sing-box 订阅的域名分流规则。每项服务独立发布，两种格式的匹配范围一致。规则只决定匹配范围，出口策略由客户端指定。

| 服务 | Surge | sing-box | 首版覆盖 |
| --- | --- | --- | --- |
| Binance | [binance.list](https://raw.githubusercontent.com/Sweiry/Rules/main/Surge/binance.list) | [binance.json](https://raw.githubusercontent.com/Sweiry/Rules/main/sing-box/binance.json) | 8 个后缀和 2 个精确行情主机名 |
| PayPal | [paypal.list](https://raw.githubusercontent.com/Sweiry/Rules/main/Surge/paypal.list) | [paypal.json](https://raw.githubusercontent.com/Sweiry/Rules/main/sing-box/paypal.json) | 11 个后缀，不使用品牌关键词 |
| 中银香港 | [bochk.list](https://raw.githubusercontent.com/Sweiry/Rules/main/Surge/bochk.list) | [bochk.json](https://raw.githubusercontent.com/Sweiry/Rules/main/sing-box/bochk.json) | `bochk.com` 及其子域名 |
| 汇丰香港 | [hsbc_hk.list](https://raw.githubusercontent.com/Sweiry/Rules/main/Surge/hsbc_hk.list) | [hsbc_hk.json](https://raw.githubusercontent.com/Sweiry/Rules/main/sing-box/hsbc_hk.json) | `hsbc.com.hk` 及其子域名 |

首版聚焦各服务的核心域名。两家香港银行不覆盖其他银行、集团海外分行或共享客服和风控服务。PayPal 不按 User-Agent 匹配。未验证所有 App 和登录后场景，不能据此判断网站真伪或决定流量是否需要代理。

## 订阅

[Surge](https://manual.nssurge.com/rules/ruleset.html) 在 `[Rule]` 中按需引用。以下以中银香港为例，使用时可更换 URL 和策略。

```ini
RULE-SET,https://raw.githubusercontent.com/Sweiry/Rules/main/Surge/bochk.list,DIRECT,extended-matching,update-interval=86400
```

[sing-box 1.14+](https://sing-box.sagernet.org/en/docs/configuration/rule-set/) 可将以下对象加入 `route.rule_set`，再在路由或 DNS 规则中按标签引用。将 `Proxy` 换成已有的下载代理或选择器标签。已配置默认 HTTP 客户端时可省略 `http_client`。下载出口不决定业务流量的出口。

```json
{
  "type": "remote",
  "tag": ["binance", "paypal", "bochk", "hsbc_hk"],
  "format": "source",
  "url": "https://raw.githubusercontent.com/Sweiry/Rules/main/sing-box/{tag}.json",
  "http_client": {"detour": "Proxy"},
  "update_interval": "24h"
}
```

## 来源与复现

域名后缀从 [V2Fly domain-list-community](https://github.com/v2fly/domain-list-community/tree/e94a158378ed32c15e3870bdee757fbfb4f4a62b/data) 的 `binance`、`paypal`、`boc`、`hsbc` 分类筛选，保留[原始许可](LICENSE.v2fly)。两个行情主机名来自[币安公开行情文档](https://github.com/binance/binance-spot-api-docs/blob/bbc11e79619c2f8e864e20f03222d67992ebcce2/faqs/market_data_only.md)，仅按完整主机名匹配。

使用 Python 3.9+ 和 curl 运行 `python3 build.py`，从固定版本重新生成两种格式。更新时先核对上游差异，再修改版本和筛选表。抓取失败、已选后缀缺失或行情主机集合变化时，脚本在写入前停止。首版手动发布，客户端刷新只会获取已发布的内容。
