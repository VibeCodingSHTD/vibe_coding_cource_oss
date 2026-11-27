# Handoff: BTC 实时价格监控页

## 项目概述

一个专注于 **Bitcoin (BTC)** 实时价格追踪的单页应用。通过调用 CoinGecko API，展示 BTC/USD 的实时行情与关键市场指标，包装为 Docker 容器便于部署。

---

## BTC 数据层

### 数据源

| 属性 | 值 |
|------|-----|
| **提供商** | CoinGecko (免费公共 API) |
| **端点** | `GET https://api.coingecko.com/api/v3/coins/markets?vs_currency=usd&ids=bitcoin` |
| **响应格式** | JSON 数组，BTC 为第 0 项 |
| **数据延迟** | 接近实时（交易所聚合） |
| **速率限制** | 免费版约 10-30 次/分钟 |

### 获取的 BTC 字段

| 字段 | 说明 | 示例值 |
|------|------|--------|
| `current_price` | BTC 当前 USD 价格 | `77950.00` |
| `price_change_percentage_24h` | 24h 涨跌幅（%） | `0.48` |
| `high_24h` | 过去 24h 最高价 | `78146.00` |
| `low_24h` | 过去 24h 最低价 | `77238.00` |
| `total_volume` | 24h 全球交易量（USD） | `17090000000` |
| `market_cap_rank` | 市值排名（始终 #1） | `1` |

### 数据刷新策略

```
首次加载: 页面打开时立即请求
刷新间隔: setInterval(fetchPrice, 30000ms)  // 30秒轮询
错误处理: 捕获异常，显示"获取数据失败，请稍后重试"
```

> 注意：CoinGecko 免费 API 偶尔返回 429（速率限制），页面会自动在下次轮询时恢复。

---

## BTC 展示层

### 页面布局（从上至下）

```
┌─────────────────────────────┐
│      [BTC Logo SVG]         │  ← 橙色圆形 + 白色 B 字母，呼吸动画
│     Bitcoin 实时价格         │  ← 渐变文字 (橙→黄)
│   Bitcoin Price in Real-Time │  ← 英文副标题
├─────────────────────────────┤
│      当前价格 (USD)          │
│       $77,950.00            │  ← 大号数字，绿色/红色随涨跌变化
│       +0.48% (24h)          │  ← 涨跌幅指示
├─────────────────────────────┤
│  24h最高    24h最低   24h交易量  │
│ $78,146   $77,238    $17.09B  │
├─────────────────────────────┤
│        市值排名 #1            │
│    最后更新: 14:50:38          │
└─────────────────────────────┘
```

### 价格波动可视化

| 状态 | 触发条件 | 视觉效果 |
|------|---------|---------|
| **上涨** | 新价格 > 前一次价格 | 价格文字变绿色，持续显示 |
| **下跌** | 新价格 < 前一次价格 | 价格文字变红色，持续显示 |
| **首次加载** | `previousPrice === null` | 默认绿色，不对比 |

价格变化状态通过 CSS class 切换实现：
```js
priceEl.classList.add('down')     // 下跌 → 红色
priceEl.classList.remove('down')  // 上涨/平 → 绿色（默认）
```

### 格式化规则

| 数据类型 | 格式化方式 | 代码 |
|---------|-----------|------|
| 价格 | `$77,950.00` | `Intl.NumberFormat('en-US', {style:'currency', currency:'USD'})` |
| 涨跌幅 | `+0.48%` / `-1.23%` | 正数加 `+` 前缀，保留 2 位小数 |
| 交易量 | `$17.09B` / `$5.2M` | `≥1B` 转 B，`≥1M` 转 M |

---

## BTC 相关文件

```
btc/
├── index.html           # BTC 价格展示页面（核心）
│   ├── CoinGecko API 调用逻辑
│   ├── BTC 价格格式化
│   ├── 涨跌状态判断
│   └── 30s 自动轮询
├── Dockerfile           # Nginx 容器封装
├── docker-compose.yml   # 端口映射 8080:80
└── handoff.md           # 本文档
```

---

## BTC 部署验证结果

**验证时间**：2026/04/26 14:50:38  
**容器状态**：`btc-price-web` (running)  
**访问地址**：http://localhost:8080

**当时 BTC 行情**：
- 价格：**$77,950.00**
- 24h涨跌：**+0.48%**（上涨）
- 24h最高：**$78,146.00**
- 24h最低：**$77,238.00**
- 24h交易量：**$17.09B**
- 市值排名：**#1**

---

## BTC 数据源替代方案

如需更换 BTC 数据源，修改 `index.html` 中的 `API_URL`：

| 提供商 | API 端点 | 特点 |
|--------|---------|------|
| **CoinGecko** (当前) | `api.coingecko.com/api/v3/coins/markets?vs_currency=usd&ids=bitcoin` | 免费，无需 Key，有速率限制 |
| CoinMarketCap | `pro-api.coinmarketcap.com/v1/cryptocurrency/quotes/latest?symbol=BTC` | 需 API Key，更稳定 |
| Binance | `api.binance.com/api/v3/ticker/24hr?symbol=BTCUSDT` | 仅 Binance 数据，低延迟 |
| OKX | `www.okx.com/api/v5/market/ticker?instId=BTC-USDT` | 仅限 OKX 交易所 |

---

## BTC 扩展建议

1. **多币种对比**：并列显示 ETH、SOL 等主流币价格
2. **K线图表**：接入 TradingView 轻量图表或自绘 Canvas K线
3. **价格预警**：设定目标价位，到达时浏览器通知
4. **链上数据**：集成 mempool.space API 显示未确认交易数、手续费
5. **恐惧贪婪指数**：调用 alternative.me API 展示市场情绪
