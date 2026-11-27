import React from 'react';
import { motion } from 'framer-motion';
import { ArrowDown, Sparkles, Zap, Globe } from 'lucide-react';

/**
 * 英雄区组件
 * - 吸引人的标题和自我介绍
 * - 动画占位图
 * - 滚动提示
 */
const Hero = () => {
  // 文字打字机动画配置
  const titleVariants = {
    hidden: { opacity: 0 },
    visible: {
      opacity: 1,
      transition: {
        staggerChildren: 0.05,
      },
    },
  };

  const letterVariants = {
    hidden: { opacity: 0, y: 50 },
    visible: {
      opacity: 1,
      y: 0,
      transition: { duration: 0.3 },
    },
  };

  // 容器淡入动画配置
  const containerVariants = {
    hidden: { opacity: 0 },
    visible: {
      opacity: 1,
      transition: {
        staggerChildren: 0.2,
        delayChildren: 0.3,
      },
    },
  };

  const itemVariants = {
    hidden: { opacity: 0, y: 20 },
    visible: {
      opacity: 1,
      y: 0,
      transition: { duration: 0.5 },
    },
  };

  return (
    <section
      id="hero"
      className="relative min-h-screen flex items-center justify-center pt-20 overflow-hidden"
    >
      {/* 背景装饰 - 渐变光晕 */}
      <div className="absolute inset-0 overflow-hidden pointer-events-none">
        <div className="absolute top-1/4 left-1/4 w-96 h-96 bg-primary/10 rounded-full blur-3xl animate-pulse" />
        <div className="absolute bottom-1/4 right-1/4 w-96 h-96 bg-primary/5 rounded-full blur-3xl animate-pulse delay-1000" />
      </div>

      <div className="relative max-w-6xl mx-auto px-4 sm:px-6 lg:px-8 py-20">
        <div className="grid lg:grid-cols-2 gap-12 items-center">
          {/* 左侧文字内容 */}
          <motion.div
            variants={containerVariants}
            initial="hidden"
            animate="visible"
            className="text-center lg:text-left"
          >
            {/* 标签 */}
            <motion.div
              variants={itemVariants}
              className="inline-flex items-center gap-2 px-4 py-2 mb-6 bg-primary/10 border border-primary/20 rounded-full text-sm text-primary"
            >
              <Sparkles size={16} />
              <span>欢迎来到我的数字空间</span>
            </motion.div>

            {/* 主标题 */}
            <motion.h1
              variants={itemVariants}
              className="text-4xl sm:text-5xl lg:text-6xl font-bold leading-tight mb-6"
            >
              构建未来的
              <br />
              <span className="text-gradient">全栈开发者</span>
            </motion.h1>

            {/* 自我介绍 */}
            <motion.p
              variants={itemVariants}
              className="text-lg text-text-secondary mb-8 max-w-xl mx-auto lg:mx-0"
            >
              我是一名热爱技术的全栈开发者，专注于使用现代 Web 技术构建
              高性能、用户友好的应用程序。从概念到部署，我享受每一个创造的过程。
            </motion.p>

            {/* CTA 按钮组 */}
            <motion.div
              variants={itemVariants}
              className="flex flex-col sm:flex-row gap-4 justify-center lg:justify-start"
            >
              <motion.a
                href="#projects"
                className="btn-primary inline-flex items-center justify-center gap-2"
                whileHover={{ scale: 1.05 }}
                whileTap={{ scale: 0.95 }}
              >
                <Zap size={18} />
                查看项目
              </motion.a>
              <motion.a
                href="#contact"
                className="btn-outline inline-flex items-center justify-center gap-2"
                whileHover={{ scale: 1.05 }}
                whileTap={{ scale: 0.95 }}
              >
                <Globe size={18} />
                联系我
              </motion.a>
            </motion.div>
          </motion.div>

          {/* 右侧占位图区域 */}
          <motion.div
            initial={{ opacity: 0, scale: 0.8 }}
            animate={{ opacity: 1, scale: 1 }}
            transition={{ duration: 0.8, delay: 0.5 }}
            className="relative"
          >
            {/* 主图容器 */}
            <div className="relative w-full aspect-square max-w-md mx-auto">
              {/* 装饰圆环 */}
              <motion.div
                animate={{ rotate: 360 }}
                transition={{ duration: 20, repeat: Infinity, ease: 'linear' }}
                className="absolute inset-0 border-2 border-dashed border-primary/30 rounded-full"
              />

              {/* 内部装饰 */}
              <motion.div
                animate={{ rotate: -360 }}
                transition={{ duration: 15, repeat: Infinity, ease: 'linear' }}
                className="absolute inset-8 border border-primary/20 rounded-full"
              />

              {/* 中心图标区域 */}
              <div className="absolute inset-16 bg-gradient-to-br from-primary/20 to-primary/5 rounded-full flex items-center justify-center glow">
                <motion.div
                  animate={{ y: [0, -10, 0] }}
                  transition={{ duration: 3, repeat: Infinity, ease: 'easeInOut' }}
                  className="text-center"
                >
                  <Code2 className="w-20 h-20 text-primary mx-auto mb-2" />
                  <span className="text-sm text-text-secondary">创造 · 构建 · 优化</span>
                </motion.div>
              </div>

              {/* 浮动装饰元素 */}
              <motion.div
                animate={{ y: [0, -15, 0] }}
                transition={{ duration: 2.5, repeat: Infinity, ease: 'easeInOut', delay: 0.5 }}
                className="absolute top-4 right-4 w-12 h-12 bg-dark-card border border-primary/30 rounded-lg flex items-center justify-center"
              >
                <span className="text-2xl">⚛️</span>
              </motion.div>

              <motion.div
                animate={{ y: [0, -12, 0] }}
                transition={{ duration: 3, repeat: Infinity, ease: 'easeInOut', delay: 1 }}
                className="absolute bottom-8 left-4 w-12 h-12 bg-dark-card border border-primary/30 rounded-lg flex items-center justify-center"
              >
                <span className="text-2xl">🚀</span>
              </motion.div>

              <motion.div
                animate={{ y: [0, -10, 0] }}
                transition={{ duration: 2, repeat: Infinity, ease: 'easeInOut', delay: 1.5 }}
                className="absolute top-1/3 left-0 w-10 h-10 bg-dark-card border border-primary/30 rounded-lg flex items-center justify-center"
              >
                <span className="text-xl">💡</span>
              </motion.div>
            </div>
          </motion.div>
        </div>

        {/* 滚动提示 */}
        <motion.div
          initial={{ opacity: 0 }}
          animate={{ opacity: 1 }}
          transition={{ delay: 1.5 }}
          className="absolute bottom-8 left-1/2 -translate-x-1/2"
        >
          <motion.div
            animate={{ y: [0, 8, 0] }}
            transition={{ duration: 1.5, repeat: Infinity }}
            className="flex flex-col items-center gap-2 text-text-muted"
          >
            <span className="text-sm">向下滚动探索</span>
            <ArrowDown size={20} className="text-primary" />
          </motion.div>
        </motion.div>
      </div>
    </section>
  );
};

// 导入 Code2 图标（修复上方引用）
import { Code2 } from 'lucide-react';

export default Hero;
