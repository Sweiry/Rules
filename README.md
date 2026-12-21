# Rules

供 Surge 和 sing-box 订阅的域名分流规则。每项服务独立发布，两种格式的匹配范围一致。规则只决定匹配范围，出口策略由客户端指定。

| 服务 | Surge | sing-box | 覆盖 |
| --- | --- | --- | --- |
| HKbank | [HKbank.list](https://raw.githubusercontent.com/Sweiry/Rules/main/Surge/HKbank.list) | [HKbank.json](https://raw.githubusercontent.com/Sweiry/Rules/main/sing-box/HKbank.json) | 28 家香港银行，36 个后缀和 24 个精确域名 |
| Binance | [binance.list](https://raw.githubusercontent.com/Sweiry/Rules/main/Surge/binance.list) | [binance.json](https://raw.githubusercontent.com/Sweiry/Rules/main/sing-box/binance.json) | 14 个后缀和 3 个行情主机名 |
| PayPal | [paypal.list](https://raw.githubusercontent.com/Sweiry/Rules/main/Surge/paypal.list) | [paypal.json](https://raw.githubusercontent.com/Sweiry/Rules/main/sing-box/paypal.json) | 11 个后缀和 7 个 Braintree 生产主机名 |

`HKbank` 已包含中银香港、汇丰香港。旧 `bochk`、`hsbc_hk` 地址仍只匹配各自原有主域及子域。迁移时用 `HKbank` 替换两条旧订阅，同步调整路由和 DNS 引用，注意文件名大小写。

## 香港银行与验证服务

- 传统银行覆盖中银香港、汇丰香港、恒生、渣打香港、工银亚洲、东亚、星展香港、花旗香港、建行亚洲、交行香港、中信银行国际、招商永隆、大新、南洋商业、华侨香港、富邦香港、集友、创兴、上海商业和大众银行香港。
- 数字银行覆盖蚂蚁、象象、富融、livi、Mox、PAO Bank、WeLab 和众安。
- 网银和登录链路包括星展的 `hk.dbs.com`、工银亚洲的 `mobilehk.icbc.com.cn`、汇丰和恒生页面引用的 `hsbc.edge.sdk.awswaf.com`。PayPal 的 `c.paypal.com` 由主域覆盖。币安的账户与 API 子域由 `binance.com` 覆盖。
- 规则按主机名匹配，无法区分同一主机上的应用、商户或国家路径。渣打的 `www.sc.com`、`retail.sc.com`、集团认证和 Braintree 生产主机可能同时服务其他地区或商户。未整域接管 `online-metrix.net`、`recaptcha.net`、`awswaf.com` 和 `cardinalcommerce.com`。
- 域名命中不能证明网站可信或保证验证成功。登录、设备绑定和支付验证期间建议保持出口稳定。出现漏匹配时，仅在本地核对脱敏域名、命中规则和出口，不上传含账户或会话信息的原始日志。

## 订阅

[Surge](https://manual.nssurge.com/rules/ruleset.html) 在 `[Rule]` 中按需引用。以下以香港银行为例，使用时可更换 URL 和策略。

```ini
RULE-SET,https://raw.githubusercontent.com/Sweiry/Rules/main/Surge/HKbank.list,DIRECT,extended-matching,update-interval=86400
```

[sing-box 1.14+](https://sing-box.sagernet.org/en/docs/configuration/rule-set/) 可将以下对象加入 `route.rule_set`，再在路由或 DNS 规则中按标签引用。将 `Proxy` 换成已有的下载代理或选择器标签。已配置默认 HTTP 客户端时可省略 `http_client`。下载出口不决定业务流量的出口。

```json
{
  "type": "remote",
  "tag": ["binance", "paypal", "HKbank"],
  "format": "source",
  "url": "https://raw.githubusercontent.com/Sweiry/Rules/main/sing-box/{tag}.json",
  "http_client": {"detour": "Proxy"},
  "update_interval": "24h"
}
```

## 来源与复现

- 香港银行主域依据[金管局银行联系页](https://www.hkma.gov.hk/eng/smart-consumers/account-opening/contact-details-of-banks/)。网银及 App 补充域名参考[汇丰](https://www.hsbc.com.hk/)、[恒生](https://www.hangseng.com/en-hk/personal/)、[星展](https://www.dbs.com.hk/personal/deposits/digital-services/ibanking)、[渣打](https://www.sc.com/hk/)、[工银亚洲](https://www.icbcasia.com/)、[众安](https://bank.za.group/en/)、[蚂蚁](https://www.antbank.hk/) 以及 [iSteed](https://ruleset.isteed.cc/List/BankHK.conf) 和 [Bwy999](https://github.com/Bwy999/Surge) 的社区记录。社区记录未逐项经过实机登录验证。
- 币安和 PayPal 的后缀从 [V2Fly](https://github.com/v2fly/domain-list-community/tree/e94a158378ed32c15e3870bdee757fbfb4f4a62b/data) 筛选，保留[原始许可](LICENSE.v2fly)。行情主机来自[币安实时行情](https://github.com/binance/binance-spot-api-docs/blob/bbc11e79619c2f8e864e20f03222d67992ebcce2/faqs/market_data_only.md)及[历史数据](https://github.com/binance/binance-public-data)。
- PayPal 核对 [FraudNet](https://developer.paypal.com/pay-upon-invoice/fraudnet)、[Braintree 生产端点](https://developer.paypal.com/braintree/docs/reference/general/braintree-ip-addresses)及[浏览器资源清单](https://developer.paypal.com/braintree/docs/reference/client-reference/javascript/v3/best-practices)。

用 Python 3.9+ 和 curl 运行 `python3 build.py`。构建时读取金管局当前链接表、固定版本的 V2Fly 和币安文档，并合并人工核对的补充项。抓取失败、已选域名缺失或行情主机集合变化时在写入前停止。新增域名需复核后纳入。安装 sing-box 后运行 `python3 check.py` 检查两端内容、代表性域名和匹配边界。手动发布，客户端刷新只会获取已发布的内容。
