import React from 'react';
import { motion } from 'framer-motion';
import {
  Layers,
  FileCode,
  Brain,
  Terminal,
  Palette,
} from 'lucide-react';

/**
 * 技能区组件
 * - 磁贴形式展示技术栈
 * - 悬停动画效果
 * - 技能等级可视化
 */
const Skills = () => {
  // 技术栈数据
  const skills = [
    {
      name: 'Next.js',
      icon: Layers,
      description: 'React 全栈框架，支持 SSR/SSG',
      level: 90,
      color: '#0070f3',
    },
    {
      name: 'TypeScript',
      icon: FileCode,
      description: '类型安全的 JavaScript 超集',
      level: 85,
      color: '#3178c6',
    },
    {
      name: 'GLM-4/5 API',
      icon: Brain,
      description: '大语言模型 API 集成与应用',
      level: 80,
      color: '#10a37f',
    },
    {
      name: 'Python',
      icon: Terminal,
      description: '后端开发与数据处理',
      level: 85,
      color: '#3776ab',
    },
    {
      name: 'Tailwind CSS',
      icon: Palette,
      description: '实用优先的 CSS 框架',
      level: 95,
      color: '#06b6d4',
    },
  ];

  // 容器动画配置
  const containerVariants = {
    hidden: { opacity: 0 },
    visible: {
      opacity: 1,
      transition: {
        staggerChildren: 0.1,
      },
    },
  };

  const cardVariants = {
    hidden: { opacity: 0, y: 30 },
    visible: {
      opacity: 1,
      y: 0,
      transition: { duration: 0.5 },
    },
  };

  return (
    <section id="skills" className="py-20 relative">
      {/* 背景装饰 */}
      <div className="absolute inset-0 bg-gradient-to-b from-transparent via-dark-lighter/50 to-transparent pointer-events-none" />

      <div className="max-w-6xl mx-auto px-4 sm:px-6 lg:px-8 relative">
        {/* 区块标题 */}
        <motion.div
          initial={{ opacity: 0, y: 20 }}
          whileInView={{ opacity: 1, y: 0 }}
          viewport={{ once: true }}
          transition={{ duration: 0.5 }}
          className="text-center mb-16"
        >
          <h2 className="text-3xl sm:text-4xl font-bold mb-4">
            技术<span className="text-gradient">栈</span>
          </h2>
          <p className="text-text-secondary max-w-2xl mx-auto">
            我精通的现代开发技术，专注于构建高性能、可维护的应用程序
          </p>
        </motion.div>

        {/* 技能卡片网格 */}
        <motion.div
          variants={containerVariants}
          initial="hidden"
          whileInView="visible"
          viewport={{ once: true, margin: '-100px' }}
          className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-3 gap-6"
        >
          {skills.map((skill, index) => {
            const Icon = skill.icon;
            return (
              <motion.div
                key={skill.name}
                variants={cardVariants}
                whileHover={{
                  y: -8,
                  transition: { duration: 0.3 },
                }}
                className="card group cursor-pointer"
              >
                {/* 图标和名称 */}
                <div className="flex items-center gap-4 mb-4">
                  <motion.div
                    whileHover={{ rotate: 10, scale: 1.1 }}
                    transition={{ duration: 0.3 }}
                    className="p-3 rounded-lg bg-dark border border-dark-border group-hover:border-primary/50 transition-colors"
                    style={{ boxShadow: `0 0 20px ${skill.color}20` }}
                  >
                    <Icon size={24} className="text-primary" />
                  </motion.div>
                  <div>
                    <h3 className="font-semibold text-lg">{skill.name}</h3>
                    <p className="text-sm text-text-muted">{skill.level}% 熟练度</p>
                  </div>
                </div>

                {/* 描述 */}
                <p className="text-text-secondary text-sm mb-4">
                  {skill.description}
                </p>

                {/* 技能条 */}
                <div className="relative h-2 bg-dark-border rounded-full overflow-hidden">
                  <motion.div
                    initial={{ width: 0 }}
                    whileInView={{ width: `${skill.level}%` }}
                    viewport={{ once: true }}
                    transition={{ duration: 1, delay: index * 0.1 + 0.3 }}
                    className="absolute h-full rounded-full"
                    style={{
                      background: `linear-gradient(90deg, ${skill.color}, ${skill.color}cc)`,
                    }}
                  />
                </div>
              </motion.div>
            );
          })}

          {/* 更多技能提示卡片 */}
          <motion.div
            variants={cardVariants}
            className="card flex flex-col items-center justify-center text-center min-h-[200px]"
          >
            <div className="text-4xl mb-4">+</div>
            <p className="text-text-secondary">
              还有更多...
              <br />
              <span className="text-sm text-text-muted">
                Git, Docker, PostgreSQL, Redis, etc.
              </span>
            </p>
          </motion.div>
        </motion.div>
      </div>
    </section>
  );
};

export default Skills;
