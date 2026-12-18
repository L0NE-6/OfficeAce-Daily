# 更新日志

## v1.3.0（2026-12-18）

- 任务中心：新增「免费开通个人体验版」一次性任务——订阅 `skus` 明确缺失/过期 `officeace.personal.package.trial` 时，经 SDK-HMAC-SHA256 调 `/v1/skus/...` 取 atomic product id 并 `POST /v1/subscription/period` 下 0 元 trial 单，回读确认生效（+500 积分）。
- trial 处理失败只附注，不改变每日奖励领取结论；新增离线测试。

## v1.2.2（2026-11-12）

- 领取后重新读取订阅，按活动 `current_value` 核对实际增量；claim 空列表作为“今日无新增”的明确回执。
- 领取前或领取后订阅不可读、结构无效或无法确认新增时，结果改为未确认/失败，不再直接报告成功。
- 新增 7 个离线回读契约测试。
- 全套 7 项测试、`py_compile` 与 `git diff --check` 通过；未使用真实账号。

## v1.2.1（2026-11-04）

- 文档发行版：同步首屏使用边界、反收费/反搬运声明、`NOTICE.md`、微信/支付宝赞赏码防诈骗提醒与六语导航。
- Release 完整包现在包含最新 README、NOTICE、docs 与图片资产；签到/领取主逻辑未变更，脚本版本仍为 `v1.2.0`。
- 验证：Markdown 渲染、相对链接、二维码资产与发布包清单检查通过；本版未使用真实账号执行签到。

## v1.2.0（2026-10-13）

- 文档补齐：README 按仓库家族统一规格重写（新增部署方式、环境变量总表、参数表、验证情况、数据文件说明、推送示例、目录结构、版本与发布、隐私说明、免责声明、支持与投喂、反馈与贡献等章节）。
- 新增：`assets/` 收款码（微信 / 支付宝）与「支持与投喂」板块。
- 新增：`requirements.txt`（说明实际零第三方依赖）。

## v1.1.0（2026-10-13）

- 新增：本机凭据读取工具 `officeace_get_token.py` —— 自动定位桌面端的 `models.json`，
  读出网关基址与 Basic 凭据（兼容 `api_key` 的 `key:secret` 写法与 `custom_headers` 里的
  `Authorization: Basic …`），直接输出可填进青龙的 `OFFICEACE_BASE_URL` / `OFFICEACE_AK` / `OFFICEACE_SK`；
  支持 `--list` / `--json` / `--path`。
- 说明：控制面临时 AK/SK/STS 不落在该配置里，签到仍需另外导入（约 2 小时过期）。

## v1.0.0（2026-10-13）

- 首个公开版本：果办（OfficeAce / OfficeClaw）每日奖励领取（每日签到 + 一次性新人礼同一动作）。
- 控制面 **V11-HMAC-SHA256** 签名（区域作用域 apic），6 个官方签名向量逐字节对拍通过。
- 领取前后读订阅、按 `current_value` 差值如实报增量；接口幂等，重复领不报错。
- 多账号、`--only` / `--query`、企业微信与 PushPlus 推送、日志脱敏、GBK 控制台安全。
