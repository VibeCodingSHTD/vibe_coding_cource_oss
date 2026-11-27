# 第零周：环境搭建

> 工欲善其事，必先利其器。
> ------《论语·卫灵公》

本课程**主推 [Oh My Pi](https://omp.sh)（命令行工具名 `omp`）**进行讲解，同时保留 [Claude Code](https://docs.anthropic.com/en/docs/claude-code/overview) 安装方式作为备选。如果你想使用其他工具，课程遇到的问题请自行研究。

## 主推：Oh My Pi 安装指引

Oh My Pi 开源免费，原生支持课堂全程使用的 DeepSeek `deepseek-v4-flash`，配合 [Agent 入门经济建议](agent-token-budget.md) 充值 100 元即可开练。

请根据你的系统选择安装方式：

- 如果你使用 `macOS` 或 `Linux`（含 Windows 的 WSL），请参考 [Oh My Pi 安装指引（主推）](setup-omp.md)
- 如果你使用 `Windows`，可在 PowerShell 中按 [Oh My Pi 安装指引（主推）](setup-omp.md) 的原生方式安装，或先装 WSL 再按 Linux 方式安装

为了确保大家都有完整的开发环境，我们在正式上课前安排一周时间完成安装。

## 备选：Claude Code 安装指引

欢迎来到 Claude Code 的安装指引页面。本教程将引导你完成 Claude Code 的安装和配置。

目前 Claude Code 原生支持 `macOS` 和 `Linux`。如果你使用的是 Windows，请通过 `WSL` 安装 Linux 环境后再继续。

### 第零周自检清单

完成安装后，请自行确认以下事项：

- 已安装好主用工具（Oh My Pi 或 Claude Code）并能正常对话打招呼
- 记录下安装过程中遇到的问题和解决方法（欢迎在仓库 GitHub Discussions 分享给后来者）

### 根据计算机环境来选择对应的安装指引

首先，请检查你电脑的操作系统：

- 如果你使用 `macOS`：主推 [Oh My Pi 安装指引（主推）](setup-omp.md)；备选 [Claude Code macOS 安装指引](setup-unix.md)
- 如果你使用 `Windows`：主推 [Oh My Pi 安装指引（主推）](setup-omp.md) 的 PowerShell 原生方式；备选 [Claude Code WSL 安装指引](setup-wsl.md)
- 如果你使用 `Linux`：主推 [Oh My Pi 安装指引（主推）](setup-omp.md)；也可以自行寻找教程安装 Claude Code


### 技术与课程问题

- 欢迎在仓库的 GitHub Discussions / Issues 提问交流，或先借助 AI 助手排查环境报错
