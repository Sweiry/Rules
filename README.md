# Rules

供 Surge 和 sing-box 订阅的域名分流规则。每项服务独立发布，两种格式的匹配范围一致。规则只决定匹配范围，出口策略由客户端指定。

| 服务 | Surge | sing-box | 覆盖 |
| --- | --- | --- | --- |
| Formula 1 / F1 TV | [formula1.list](https://raw.githubusercontent.com/Sweiry/Rules/main/Surge/formula1.list) | [formula1.json](https://raw.githubusercontent.com/Sweiry/Rules/main/sing-box/formula1.json) | 3 个后缀和 5 个精确域名 |
| HKbank | [HKbank.list](https://raw.githubusercontent.com/Sweiry/Rules/main/Surge/HKbank.list) | [HKbank.json](https://raw.githubusercontent.com/Sweiry/Rules/main/sing-box/HKbank.json) | 28 家香港银行，36 个后缀和 24 个精确域名 |
| Binance | [binance.list](https://raw.githubusercontent.com/Sweiry/Rules/main/Surge/binance.list) | [binance.json](https://raw.githubusercontent.com/Sweiry/Rules/main/sing-box/binance.json) | 14 个后缀和 3 个行情主机名 |
| PayPal | [paypal.list](https://raw.githubusercontent.com/Sweiry/Rules/main/Surge/paypal.list) | [paypal.json](https://raw.githubusercontent.com/Sweiry/Rules/main/sing-box/paypal.json) | 11 个后缀和 7 个 Braintree 生产主机名 |

`HKbank` 已包含中银香港、汇丰香港。旧 `bochk`、`hsbc_hk` 地址仍只匹配各自原有主域及子域。迁移时用 `HKbank` 替换两条旧订阅，同步调整路由和 DNS 引用，注意文件名大小写。

## Formula 1 / F1 TV

将 `formula1` 放在通用流媒体、CDN 和地区规则之前，登录、选片、直播与回放使用同一出口。若原配置使用 `formula1` 关键词，请在路由以及已有的 DNS 分流中同步替换，仅删除该关键词，保留同一条规则中的其他条件。播放期间尽量避免切换节点。

- `formula1.com` 覆盖 [F1 TV](https://f1tv.formula1.com/)、[账户](https://account.formula1.com/)、OTT、媒体资源和实时计时等子域。`f1.com` 和 `f1tv.com` 来自 [V2Fly](https://github.com/v2fly/domain-list-community/blob/e94a158378ed32c15e3870bdee757fbfb4f4a62b/data/formula1)。观看入口以 F1 TV 官网为准。
- 直播 CDN `f1prodlive.akamaized.net` 参考[社区流媒体清单](https://github.com/1-stream/1stream-public-utils/blob/main/stream.text.list)。另按登录页和其公开脚本精确收录 OPIN、PingOne 的四个主机。其他应用若访问相同的身份服务主机也会命中。
- 不整域匹配 Akamai、CloudFront、PingOne 和 OPIN。播放器的测试素材、统计服务和广告域名不作为播放依赖加入。实际分片和授权服务可能随地区、比赛和设备变化。规则测试不包含付费实播，播放故障还可核对[官方错误码](https://f1help.formula1.com/article/error-codes)与[设备支持](https://f1help.formula1.com/article/Supported-devices)。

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
  "tag": ["formula1", "binance", "paypal", "HKbank"],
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

## 日常更新和复核

[每日检查](https://github.com/Sweiry/Rules/actions/workflows/rules.yml) 计划于北京时间 05:17 运行，也支持从 main 手动触发。检查 V2Fly 三个服务分类、金管局银行表、币安行情文档、PayPal 的 Braintree 生产端点、F1 TV 入口及账户网页和脚本。只读取公开资料。客户端按自己的周期刷新。

- [updates.json](updates.json) 中的 `auto` 保留已自动收录的精确主机。仅允许币安官方文档中已知行情主机的数字或地区变体，以及 Braintree 官方生产清单中已知网关的数字变体。匹配范围见 [update.py](update.py)。不自动添加域名后缀。
- `review` 列出相对 [官方来源基线](baseline.json) 和 V2Fly 固定版本的新增、缺失项。新主域、共享服务和社区变更只供复核。来源缺失不会自动删规则。审核后修改 `build.py` 的收录清单，按来源更新基线。上游仅短暂变化时可查 Git 历史。
- 每月复核最近的运行状态、待审项、自动补充、遗漏和跨服务影响。`month` 记录最近一次检查通过的月份，同月内容无变化时不提交。上游不可用、异常变化、冲突或测试失败均停止发布。回退时恢复上一版状态和两端规则，再复核上游及允许范围。

本地用 Python 3.9+、curl 和 sing-box 复现。只重建已发布规则时跳过联网步骤 `update.py`。

```sh
python3 -B -m unittest test_update
python3 -B update.py
python3 -B build.py
python3 -B check.py
git diff -- updates.json Surge sing-box
```
