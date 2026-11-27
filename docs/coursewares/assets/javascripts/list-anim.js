const listAnim = {
    // 存储每个播放器的状态
    instances: new Map(),

    init() {
        document.querySelectorAll('.list-anim-player').forEach((container) => {
            // 策略1：从已渲染的 <img> 标签中提取（兼容 markdown="1" 的情况）
            let frames = Array.from(container.querySelectorAll('.anim-source img'))
                .map(img => img.getAttribute('src'));

            // 策略2：从原始 Markdown 文本中提取（默认情况）
            if (frames.length === 0) {
                const sourceEl = container.querySelector('.anim-source');
                if (sourceEl) {
                    const text = sourceEl.textContent;
                    const regex = /!\[.*?\]\((.*?)\)/g;
                    let match;
                    while ((match = regex.exec(text)) !== null) {
                        frames.push(match[1]);
                    }
                }
            }

            if (frames.length === 0) return;

            // 初始化状态
            const state = {
                frames: frames,
                currentIndex: 0,
                isPlaying: false,
                timer: null,
                displayImg: container.querySelector('.anim-img'),
            };

            // 显示第一帧并固定容器高度，防止切换时页面抖动
            if (state.displayImg) {
                state.displayImg.src = frames[0];
                state.displayImg.style.width = '100%';
                state.displayImg.style.height = '400px';
                state.displayImg.style.objectFit = 'contain';
                state.displayImg.style.display = 'block';
                state.displayImg.style.borderRadius = '8px';
                state.displayImg.style.background = '#f5f5f5';
            }

            // Material 风格样式化播放器
            this.stylePlayer(container);

            // 将状态存入 Map，使用容器作为 Key
            this.instances.set(container, state);
        });
    },

    stylePlayer(container) {
        // 容器卡片样式
        container.style.background = 'var(--md-default-bg-color, #ffffff)';
        container.style.borderRadius = '12px';
        container.style.boxShadow = '0 1px 3px rgba(0,0,0,0.12), 0 1px 2px rgba(0,0,0,0.24)';
        container.style.padding = '20px';
        container.style.display = 'flex';
        container.style.flexDirection = 'column';
        container.style.alignItems = 'center';
        container.style.gap = '16px';
        container.style.margin = '16px 0';
        container.style.maxWidth = '100%';
        container.style.overflow = 'hidden';

        // 找到包裹内容的 <p>（MkDocs markdown="1" 副作用）
        const p = container.querySelector('p');
        if (p) {
            p.style.display = 'flex';
            p.style.flexDirection = 'column';
            p.style.alignItems = 'center';
            p.style.gap = '12px';
            p.style.margin = '0';
            p.style.width = '100%';

            // 把按钮提取到独立的 flex 行
            const buttons = Array.from(p.querySelectorAll('button'));
            if (buttons.length > 0) {
                const btnRow = document.createElement('div');
                btnRow.style.display = 'flex';
                btnRow.style.gap = '8px';
                btnRow.style.marginTop = '4px';

                buttons.forEach((btn, i) => {
                    // Material 按钮样式
                    const isPlay = btn.innerText.includes('播放') || btn.innerText.includes('暂停');
                    btn.style.background = isPlay ? '#3f51b5' : '#e8eaf6';
                    btn.style.color = isPlay ? '#ffffff' : '#3f51b5';
                    btn.style.border = 'none';
                    btn.style.borderRadius = '6px';
                    btn.style.padding = '10px 20px';
                    btn.style.cursor = 'pointer';
                    btn.style.fontSize = '14px';
                    btn.style.fontWeight = '500';
                    btn.style.transition = 'all 0.2s ease';
                    btn.style.minWidth = '80px';
                    btn.style.textAlign = 'center';

                    btn.onmouseenter = () => {
                        btn.style.background = isPlay ? '#303f9f' : '#c5cae9';
                        btn.style.boxShadow = '0 2px 4px rgba(0,0,0,0.15)';
                    };
                    btn.onmouseleave = () => {
                        btn.style.background = isPlay ? '#3f51b5' : '#e8eaf6';
                        btn.style.boxShadow = 'none';
                    };

                    btnRow.appendChild(btn);
                });

                p.appendChild(btnRow);
            }
        }
    },

    update(container) {
        const s = this.instances.get(container);
        if (s && s.displayImg) {
            s.displayImg.src = s.frames[s.currentIndex];
        }
    },

    next(btn) {
        const container = btn.closest('.list-anim-player');
        const s = this.instances.get(container);
        if (!s) return;
        s.currentIndex = (s.currentIndex + 1) % s.frames.length;
        this.update(container);
    },

    prev(btn) {
        const container = btn.closest('.list-anim-player');
        const s = this.instances.get(container);
        if (!s) return;
        s.currentIndex = (s.currentIndex - 1 + s.frames.length) % s.frames.length;
        this.update(container);
    },

    toggle(btn) {
        const container = btn.closest('.list-anim-player');
        const s = this.instances.get(container);
        if (!s) return;

        if (s.isPlaying) {
            // 执行暂停
            clearInterval(s.timer);
            btn.innerText = "播放";
            s.isPlaying = false;
        } else {
            // 执行播放
            btn.innerText = "暂停";
            s.isPlaying = true;
            s.timer = setInterval(() => {
                this.next(btn);
            }, 1000); // 1秒/张
        }
    }
};

// 确保在 MkDocs 渲染完成后执行初始化
document.addEventListener('DOMContentLoaded', () => {
    listAnim.init();
});
