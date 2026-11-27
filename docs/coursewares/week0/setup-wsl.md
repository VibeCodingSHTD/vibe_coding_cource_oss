---
title: "Claude Code + GLM Windows WSL 安装 SOP"
date: 2026-03-30
tags:
  - claude-code
  - glm
  - wsl
  - windows
  - sop
---

# Claude Code + GLM Windows WSL 安装 SOP

## 适用场景

本文适用于以下环境：

- Windows 主机
- 使用 WSL 2 作为开发终端
- 使用带代理/梯子的网络方式
- 在 WSL 中安装并运行 Claude Code
- 通过智谱 `GLM Coding Plan` 接入 `GLM-5.1` 或 `GLM-5`


## 技术咨询

- 豆包或任意大模型助手，用于快速排查环境与报错问题：[https://www.doubao.com/chat/](https://www.doubao.com/chat/)
- 仓库 GitHub Discussions / Issues，向社区同学交流经验


## 官方参考

- 智谱 Claude Code 接入文档：[Link](https://docs.bigmodel.cn/cn/coding-plan/tool/claude)
- 智谱 Coding Tool Helper：[Link](https://docs.bigmodel.cn/cn/coding-plan/extension/coding-tool-helper)
- 智谱 GLM Coding Plan FAQ：[Link](https://docs.bigmodel.cn/cn/coding-plan/faq)
- 智谱开放平台：[Link](https://open.bigmodel.cn/)
- Microsoft Learn: Install WSL：[Link](https://learn.microsoft.com/en-us/windows/wsl/install)
- Microsoft Learn: WSL networking：[Link](https://learn.microsoft.com/en-us/windows/wsl/networking)
- Microsoft Learn: Node.js on WSL：[Link](https://learn.microsoft.com/en-us/windows/dev-environment/javascript/nodejs-on-wsl)
- Git for Windows：[Link](https://git-scm.com/download/win)
- VS Code Windows 安装：[Link](https://code.visualstudio.com/docs/setup/windows)
- VS Code WSL 教程：[Link](https://code.visualstudio.com/docs/remote/wsl-tutorial)
- VS Code WSL 插件：[Link](https://marketplace.visualstudio.com/items?itemName=ms-vscode-remote.remote-wsl)
- VS Code Remote Development 概览：[Link](https://code.visualstudio.com/docs/remote/remote-overview)



## 总体思路

安装顺序建议固定为：

1. 在 Windows 上安装并启用 WSL 2
2. 在 Windows 上安装 VS Code
3. 在 Windows 上安装 WSL 扩展，并以 WSL Remote 方式打开 Linux 工作目录
4. 在 Windows 上确认代理/VPN 已可用，并在 WSL 的 Ubuntu 中配置代理继承
5. 在 WSL 中安装 `git`、`nvm`、`Node.js`
6. 在 WSL 中安装 `Claude Code`
7. 使用智谱官方 `coding-helper` 把 Claude Code 接到 GLM
8. 启动 `claude` 并验证模型映射

## 前置准备

### 1. Windows 侧准备

- 建议使用 `Windows 11`
- 若为 `Windows 10`，建议至少 `2004 / Build 19041+`
- 安装 `Git for Windows`
- 确保本机代理/VPN 已可正常连接外网

### 2. 建议准备的信息

- 智谱开放平台账号
- 已开通的 `GLM Coding Plan`
- 一枚可用的智谱 API Key
- 代理端口信息，例如 `7890`

## 步骤一：安装 WSL 2

在按win键打开windows菜单，搜索`PowerShell`，**右键点击**以管理员身份打开 `PowerShell`，执行：

<figure markdown="span">
    ![Windows 搜索 PowerShell 并以管理员身份运行](/week0/imgs/wsl-real-step1-powershell.png){ width="34%" }
    <figcaption>在 Windows 开始菜单中搜索 PowerShell，并选择“以管理员身份运行”</figcaption>
</figure>

```powershell
wsl --install -d Ubuntu
```

如果安装过程卡住，或者长时间停在下载阶段，可改用微软官方的 web 下载方式：

```powershell
wsl --install --web-download -d Ubuntu
```

安装完成后，重启 Windows。

重启后进入win菜单，搜索并打开 Ubuntu，按提示创建：

<figure markdown="span">
    ![Windows 搜索 Ubuntu](/week0/imgs/wsl-real-step1-ubuntu.png){ width="36%" }
    <figcaption>重启后在开始菜单中搜索 Ubuntu，首次打开时会进入 WSL 初始化流程</figcaption>
</figure>

- Linux 用户名
- Linux 密码

然后回到 `PowerShell` 检查 WSL 状态：

```powershell
wsl --status
wsl -l -v
```

如果 Ubuntu 不是 WSL 2，部分功能可能缺失，应执行：

```powershell
wsl --set-version Ubuntu 2
```

## 步骤二：在 Windows 上安装 VS Code

建议直接使用 VS Code 官方 Windows 安装程序。

操作步骤：

1. 打开 VS Code 官方 Windows 安装页
2. 下载 Windows Installer，也就是 `VSCodeUserSetup-{version}.exe`
3. 双击安装，按默认设置完成安装即可
4. 安装完成后，重新打开 `PowerShell` 或 WSL 终端

根据 VS Code 官方文档，安装程序会把 `code` 加入 Windows 的 `%PATH%`。  
如果你安装后马上执行 `code` 提示找不到命令，通常只需要重开终端即可。

可在 Windows 终端中验证：

```powershell
code --version
```

## 步骤三：安装 WSL 插件并用 VS Code 打开 Ubuntu 工作目录

### 1. 安装 WSL 插件

在 Windows 上启动 VS Code，按 `Ctrl+Shift+X` 打开扩展面板，搜索并安装：

- `WSL`
- 发布者：`Microsoft`
- 扩展标识：`ms-vscode-remote.remote-wsl`

<figure markdown="span">
    ![VS Code 中搜索并安装 WSL 扩展](/week0/imgs/wsl-real-step3-extension.png){ width="46%" }
    <figcaption>在 VS Code 扩展面板里搜索 WSL，并安装 Microsoft 官方扩展</figcaption>
</figure>

如果你之后还会用到 SSH、容器或 Tunnel，也可以直接安装官方的 `Remote Development` 扩展包。  
但对当前这份 SOP 来说，**必需的是 `WSL` 插件**。

### 2. 以 WSL Remote 模式打开项目

推荐方式是在 WSL 终端里进入项目目录后直接执行：

```bash
cd ~/your-project
code .
```

根据 VS Code 官方 WSL 教程，第一次这样启动时，VS Code 会自动在 WSL 里安装一份对应版本的 VS Code Server。  
如果弹出允许访问 Node.js-based server 的提示，选择允许即可。

也可以从 VS Code 图形界面进入 WSL：

1. 按 `F1` 打开命令面板
2. 输入 `WSL: New Window`
3. 在新窗口中选择 `Open Folder`
4. 打开 WSL 中的 Linux 路径，例如 `/home/<用户名>/project`

### 3. 判断当前是否真的连在 WSL 上

连接成功后，至少会看到这些现象：

- 左下角状态栏显示类似 `WSL: Ubuntu`
- `Terminal > New Terminal` 打开的是 WSL 里的 shell
- 打开项目后，文件路径显示为 Linux 路径

<figure markdown="span">
    ![VS Code 底部显示 WSL Ubuntu 状态](/week0/imgs/wsl-real-step3-status.png){ width="42%" }
    <figcaption>左下角状态栏显示 `WSL: Ubuntu-22.04`，说明当前窗口已经真正连接到 WSL</figcaption>
</figure>

### 4. WSL 插件的实际使用规则

这部分很关键：

- **VS Code 的界面运行在 Windows 上**
- **终端、命令、调试、以及大部分和项目相关的扩展运行在 WSL 里**

连接到 WSL 后，扩展面板里通常会出现类似 `WSL: Ubuntu - Installed` 的分区。  
如果你安装的是语言类扩展，例如 Python、Go、C/C++、ESLint 等，推荐在 **WSL 上下文** 中安装，这样它们会直接使用 WSL 内部的解释器、编译器和依赖。

一个实用判断方式是：

- 改界面主题、图标、快捷键的扩展，通常装在 Windows 本地即可
- 跟项目运行、Lint、调试、补全有关的扩展，通常应装在 `WSL: Ubuntu`

### 5. 与 WSL 配合时的建议

如果你的项目代码、Node.js、Python、Claude Code 都放在 WSL 的 Linux 文件系统中，推荐始终用 WSL Remote 方式打开项目。  
基于 VS Code 官方文档的说明，可以推断出：如果只是把 `\\wsl.localhost\...` 当作普通 Windows 文件夹打开，很多终端、调试和扩展能力会落回 Windows 上下文，达不到“工具链全部跑在 Linux 里”的效果。

## 步骤四：让 WSL 继承宿主机的网络方式

为了让 WSL 尽量保持与 Windows 宿主机一致的镜像网络模式，这一步很重要。  
即使 Windows 侧已经配置好了可访问外部网络的环境，`npm`、`npx`、`claude` 在 WSL 里也不一定会自动沿用同样的网络设置。  
如果你的宿主机已经通过科学上网等方式具备稳定的外网访问能力，通常也需要把这套网络出口一并传递给 WSL。

根据微软当前文档：

- `networkingMode=mirrored`
- `dnsTunneling=true`
- `autoProxy=true`

这组能力主要面向 **Windows 11 22H2 及以上**。  
如果你使用的是 **Windows 10**，或者当前机器无法启用 mirrored networking，推荐直接跳到下面的“Windows 10 替代方案”。

### 1. Windows 11 22H2+：启用 mirrored networking + autoProxy

编辑（这里建议用[VSCode](https://code.visualstudio.com/) 编辑） Windows 用户目录下的 `C:\Users\你的用户名\.wslconfig`：

```ini
[wsl2]
networkingMode=mirrored
dnsTunneling=true
autoProxy=true
```

保存后在 `PowerShell` 执行：

```powershell
wsl --shutdown
```

然后重新打开 Ubuntu。

这一步的目标，是让 WSL 的网络行为尽量贴近宿主机，而不是在 Linux 子系统里重新搭一套独立配置。

### 2. Windows 10 / mirrored 不可用：在 WSL 内单独配置网络环境

如果你使用的是 Windows 10，较实用的一条路线是在 WSL 内直接维护一套独立网络环境。  
这里可以参考第三方项目 [nelvko/clash-for-linux-install](https://github.com/nelvko/clash-for-linux-install)。

按该项目 README 当前示例，可在 WSL 中执行：

```bash
git clone --branch master --depth 1 https://gh-proxy.org/https://github.com/nelvko/clash-for-linux-install.git
cd clash-for-linux-install
bash install.sh
```

安装完成后，常见的最小使用流程是：

```bash
clashsub add "<你的订阅链接>"
clashsub ls
clashsub use 1
clashon
```

需要关闭时可执行：

```bash
clashoff
```

如果你想检查当前状态，可执行：

```bash
clashctl status
```

这种方式的含义是：

- Windows 宿主机继续保持自己的网络配置
- WSL 内部单独维护一套网络环境
- 后续在 WSL 里执行 `git`、`npm`、`npx`、`claude` 时，通常会更稳定

补充说明：

- 这是第三方项目方案，不是微软官方提供的 WSL 网络能力
- 安装命令中的 `gh-proxy.org` 是该项目 README 当前给出的加速前缀，若后续失效，请以项目主页的最新说明为准
- 若你所在环境对订阅、端口或长期驻留服务有额外要求，也请按该项目 README / Wiki 调整

### 3. 轻量共享方式：在 `~/.bashrc` 中共享 Windows 宿主机的本地端口

如果你已经在 Windows 宿主机上配置好了本地网络工具，并且它监听的是固定端口，也可以选择更轻量的共享方式：  
直接在 WSL 的 `~/.bashrc` 中写入环境变量，让 Linux 终端启动时自动继承这套网络出口。

先编辑：

```bash
nano ~/.bashrc
```

加入例如下面这几行：

```bash
HOST_IP=$(ip route show | awk '/default/ {print $3}')
export http_proxy="http://$HOST_IP:7890"
export https_proxy="http://$HOST_IP:7890"
export HTTP_PROXY="$http_proxy"
export HTTPS_PROXY="$https_proxy"
export all_proxy="socks5://$HOST_IP:7890"
export ALL_PROXY="$all_proxy"
export no_proxy="localhost,127.0.0.1,::1"
export NO_PROXY="$no_proxy"
```

保存后执行：

```bash
source ~/.bashrc
```

如果你机器上的本地端口不是 `7890`，请按实际情况替换。  
这里的关键点是：优先通过 `ip route show` 动态拿到 Windows 宿主机 IP，再把 `http_proxy` / `https_proxy` / `all_proxy` 一起导出，避免直接把地址写死成 `127.0.0.1`。

这种方式适合：

- 你已经在 Windows 侧维持了一套稳定的本地网络环境
- 只希望让 WSL 里的 `git`、`curl`、`npm`、`npx`、`claude` 直接复用
- 不想在 WSL 内再单独安装一套长期驻留服务

### 4. 兜底方式：在 WSL 中补充网络环境变量

先在 WSL 中查看 Windows 主机的默认网关地址：

```bash
ip route show | grep -i default | awk '{ print $3 }'
```

假设宿主机对应的本地网络端口为 `7890`，可在 WSL 中设置：

```bash
export HTTP_PROXY=http://127.0.0.1:7890
export HTTPS_PROXY=http://127.0.0.1:7890
```

如果 `127.0.0.1` 不通，则改为 Windows 主机 IP：

```bash
export HTTP_PROXY=http://<Windows主机IP>:7890
export HTTPS_PROXY=http://<Windows主机IP>:7890
```

如需长期生效，把上述两行加入 `~/.bashrc`，然后执行：

```bash
source ~/.bashrc
```

## 步骤五：在 WSL 中安装基础开发环境

进入 Ubuntu 后执行：

```bash
sudo apt update
sudo apt upgrade -y
sudo apt install -y curl git build-essential ca-certificates
git --version
```

## 步骤六：在 WSL 中安装 Node.js

微软对 WSL 的建议是优先使用 `nvm` 管理 Node.js 版本。

在 WSL 中执行：

```bash
curl -o- https://raw.githubusercontent.com/nvm-sh/nvm/master/install.sh | bash
source ~/.bashrc
command -v nvm
nvm install --lts
node --version
npm --version
```

如果你之前已经通过 `apt` 装过旧版 `nodejs/npm`，建议先清理后再改用 `nvm`，避免版本混装。

## 步骤七：在 WSL 中安装 Claude Code

继续在 Ubuntu 中执行：

```bash
npm install -g @anthropic-ai/claude-code
claude --version
```

此时先不要急着直接裸跑 `claude`，下一步应先把它接入智谱 GLM。

## 步骤八：准备智谱账号与 API Key

登录智谱开放平台：

- 确认账号状态正常
- 确认已开通 `GLM Coding Plan`
- 创建并保存 API Key

相关入口：

- [开放平台](https://open.bigmodel.cn/)
- [FAQ](https://docs.bigmodel.cn/cn/coding-plan/faq)

## 步骤九：使用官方 Helper 接入 GLM

智谱官方推荐通过 `coding-helper` 完成安装与配置。

在 WSL 中执行：

```bash
npx @z_ai/coding-helper
```

按提示依次完成：

1. 选择语言
2. 选择编码套餐
3. 输入智谱 API Key
4. 选择 `Claude Code`
5. 安装或检测依赖
6. 装载套餐配置

如果你想把 Helper 全局安装，方便后续排查，可执行：

```bash
npm install -g @z_ai/coding-helper
coding-helper doctor
```

## 步骤十：手动配置方式（兜底）

如果自动向导没有成功，可按智谱文档在 WSL 中手动配置。

### 1. 编辑 `~/.claude/settings.json`

```json
{
  "env": {
    "ANTHROPIC_AUTH_TOKEN": "你的智谱API Key",
    "ANTHROPIC_BASE_URL": "https://open.bigmodel.cn/api/anthropic",
    "API_TIMEOUT_MS": "3000000",
    "CLAUDE_CODE_DISABLE_NONESSENTIAL_TRAFFIC": 1,
    "ANTHROPIC_DEFAULT_HAIKU_MODEL": "glm-4.5-air",
    "ANTHROPIC_DEFAULT_SONNET_MODEL": "glm-5-turbo",
    "ANTHROPIC_DEFAULT_OPUS_MODEL": "glm-5.1"
  }
}
```

若你希望固定为 `GLM-5`，可将最后一项改为：

```json
"ANTHROPIC_DEFAULT_OPUS_MODEL": "glm-5"
```

### 2. 编辑 `~/.claude.json`

```json
{
  "hasCompletedOnboarding": true
}
```

## 步骤十一：启动并验证

重新打开一个新的 WSL 终端窗口，进入你的项目目录后执行：

```bash
claude
```

如首次提示是否使用当前 API Key，选择 `Yes`。

进入后执行：

```text
/status
```

重点确认：

- Claude Code 已正常启动
- 当前模型映射已切换到 GLM
- 未再出现地区限制或网络错误

## 常见问题

### 1. `npx @z_ai/coding-helper` 报 `Network Error`

优先检查：

- Windows 代理是否仍在线
- WSL 是否已应用 `.wslconfig`
- `HTTP_PROXY` 和 `HTTPS_PROXY` 是否已正确设置
- 代理端口是否真的对 WSL 可达

### 2. `claude` 启动后仍无法使用

优先检查：

- `~/.claude/settings.json` 是否为合法 JSON
- 是否重新开了新终端
- API Key 是否可用
- `ANTHROPIC_BASE_URL` 是否写成 `https://open.bigmodel.cn/api/anthropic`

### 3. Claude Code 版本兼容问题

智谱文档当前提示：`Claude Code 2.1.69` 存在已知问题。  
如遇异常，先尝试升级：

```bash
claude update
```

若暂时仍处在该版本，可临时增加：

```bash
export ENABLE_TOOL_SEARCH=0
export CLAUDE_CODE_DISABLE_EXPERIMENTAL_BETAS=1
```

### 4. Helper 装完后模型仍不对

可再次运行：

```bash
coding-helper doctor
```

或回退到手动配置方式，重点检查 `~/.claude/settings.json` 中的模型映射。

## 推荐检查清单

完成安装后，至少确认以下事项：

- `wsl -l -v` 中 Ubuntu 为 `VERSION 2`
- WSL 终端中 `node --version` 与 `npm --version` 正常
- `claude --version` 正常输出
- `npx @z_ai/coding-helper` 能够联网执行
- `claude` 启动后 `/status` 显示 GLM 映射

## 备注

这套方案的关键点不在“是否已经开了梯子”，而在于 **WSL 内的 Node.js 进程是否真的拿到了代理配置**。  
如果安装过程卡在代理、超时、证书、`npm` 联网、`Network Error` 或 `coding-helper doctor` 这类环节，建议结合具体终端报错信息，先确认 Windows 代理端口与 WSL 网络连通性。
