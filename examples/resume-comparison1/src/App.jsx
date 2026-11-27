import React from 'react';
import { motion, AnimatePresence } from 'framer-motion';
import Navbar from './components/Navbar';
import Hero from './components/Hero';
import Skills from './components/Skills';
import Projects from './components/Projects';
import Contact from './components/Contact';

/**
 * 主应用组件
 * 包含所有页面区块和全局动画配置
 */
function App() {
  return (
    <div className="relative">
      {/* 固定导航栏 */}
      <Navbar />

      {/* 主内容区域 */}
      <main className="relative">
        {/* 页面区块淡入动画配置 */}
        <AnimatePresence mode="wait">
          <motion.div
            initial={{ opacity: 0 }}
            animate={{ opacity: 1 }}
            transition={{ duration: 0.5 }}
          >
            {/* 英雄区 - 个人介绍 */}
            <Hero />

            {/* 技能区 - 技术栈展示 */}
            <Skills />

            {/* 项目区 - 作品展示 */}
            <Projects />

            {/* 联系区 - 联系表单 */}
            <Contact />
          </motion.div>
        </AnimatePresence>
      </main>

      {/* 页脚 */}
      <footer className="py-8 text-center text-text-muted border-t border-dark-border">
        <p>© 2024 全栈开发者. 使用 React + Tailwind CSS 构建</p>
      </footer>
    </div>
  );
}

export default App;
