# Agent 入门经济建议

课程原则：

<figure markdown="span">
![课程 Policy：Token 自费](/week0/imgs/token-selfpay-policy.webp){ width="80%" }
<figcaption>课程 Policy：Token 自费</figcaption>
</figure>

## 先说结论

自学没有「退学」一说，但**不自备 token，基本学不到东西**——课程全程用 DeepSeek API 做实验，没有余额就只能看别人练。

## 为什么 Token 必须自费

把上面这张 PPT 读一遍就够了：

- **Token 是 AI 时代的实验耗材**：亲自使用，才能形成成本—质量—延迟意识
- **真正稀缺的不是 token**，而是值得花 token 的问题、清晰约束和可靠验收
- 不需要 **tokenmaxxing**：按课程节奏用，够用就好

## 充值 100 元（DeepSeek）

全程在 [platform.deepseek.com](https://platform.deepseek.com/)：

1. 打开 <https://platform.deepseek.com/>，用**微信扫码**或邮箱注册 / 登录
2. 左侧菜单进入「**充值 / Billing**」
3. 充值金额选 **100 元**，支付方式选「微信支付」或「支付宝」
4. 扫码付款，几秒到账；回到「用量信息」页确认余额

到账后再做一件事：在「**API Keys**」页创建一个 Key（`sk-...`），后续接入工具时使用。

!!! tip "两个提醒"
    - 余额不过期，不用反复充值；Key 不要提交到 Git、不要公开分享
    - 具体档位与定价以平台页面为准

## 100 元能用多久

课程课堂全程 **deepseek-v4-flash**，单价很便宜——只按课程节奏做实验的话，**100 元够用 1–2 个月**。

想更省，记住三点：

- 只跑被布置的实验，不同时开一堆无关任务
- 复用上下文，别每轮都清空重传（输入缓存会打折）
- 报错先自己读日志、缩小范围，再交给 Agent
