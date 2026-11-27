import React from 'react';
import { motion } from 'framer-motion';
import { Github, ExternalLink, Folder } from 'lucide-react';

/**
 * 项目区组件
 * - 展示 3 个项目卡片
 * - 每个卡片包含名称、描述、技术标签、GitHub 链接
 * - 悬停动画效果
 */
const Projects = () => {
  // 项目数据
  const projects = [
    {
      id: 1,
      name: 'AI 智能助手平台',
      description:
        '基于 GLM-4 API 构建的智能对话平台，支持多轮对话、上下文记忆和知识库检索。采用 Next.js 14 App Router 架构，实现了流式响应和实时语音交互。',
      tags: ['Next.js', 'GLM-4 API', 'TypeScript', 'Tailwind'],
      github: 'https://github.com',
      demo: 'https://demo.example.com',
      image: null, // 使用占位符
    },
    {
      id: 2,
      name: '数据可视化仪表盘',
      description:
        '企业级数据分析仪表盘，支持实时数据流处理、自定义图表配置和报告导出。后端使用 Python FastAPI，前端采用 React + D3.js 实现。',
      tags: ['Python', 'React', 'D3.js', 'FastAPI'],
      github: 'https://github.com',
      demo: null,
      image: null,
    },
    {
      id: 3,
      name: '开发者工具集',
      description:
        '面向开发者的在线工具集合，包含代码格式化、JSON 处理、正则测试等实用工具。采用纯前端实现，支持离线使用和快捷键操作。',
      tags: ['TypeScript', 'React', 'IndexedDB'],
      github: 'https://github.com',
      demo: 'https://tools.example.com',
      image: null,
    },
  ];

  // 容器动画配置
  const containerVariants = {
    hidden: { opacity: 0 },
    visible: {
      opacity: 1,
      transition: {
        staggerChildren: 0.15,
      },
    },
  };

  const cardVariants = {
    hidden: { opacity: 0, y: 40 },
    visible: {
      opacity: 1,
      y: 0,
      transition: { duration: 0.6, ease: 'easeOut' },
    },
  };

  return (
    <section id="projects" className="py-20 relative">
      <div className="max-w-6xl mx-auto px-4 sm:px-6 lg:px-8">
        {/* 区块标题 */}
        <motion.div
          initial={{ opacity: 0, y: 20 }}
          whileInView={{ opacity: 1, y: 0 }}
          viewport={{ once: true }}
          transition={{ duration: 0.5 }}
          className="text-center mb-16"
        >
          <h2 className="text-3xl sm:text-4xl font-bold mb-4">
            精选<span className="text-gradient">项目</span>
          </h2>
          <p className="text-text-secondary max-w-2xl mx-auto">
            我参与开发的一些代表性项目，展示了我在不同领域的实践经验
          </p>
        </motion.div>

        {/* 项目卡片网格 */}
        <motion.div
          variants={containerVariants}
          initial="hidden"
          whileInView="visible"
          viewport={{ once: true, margin: '-50px' }}
          className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-8"
        >
          {projects.map((project) => (
            <motion.article
              key={project.id}
              variants={cardVariants}
              whileHover={{ y: -12 }}
              className="card group flex flex-col h-full"
            >
              {/* 项目图片/占位符 */}
              <div className="relative h-48 -mx-6 -mt-6 mb-4 bg-gradient-to-br from-primary/20 to-primary/5 overflow-hidden">
                {/* 网格背景 */}
                <div
                  className="absolute inset-0 opacity-20"
                  style={{
                    backgroundImage: `radial-gradient(circle at 1px 1px, rgba(255,255,255,0.15) 1px, transparent 0)`,
                    backgroundSize: '24px 24px',
                  }}
                />

                {/* 悬浮图标 */}
                <div className="absolute inset-0 flex items-center justify-center">
                  <motion.div
                    initial={{ scale: 1 }}
                    whileHover={{ scale: 1.1, rotate: 5 }}
                    className="p-6 bg-dark-card/80 backdrop-blur rounded-2xl border border-dark-border group-hover:border-primary/50 transition-colors"
                  >
                    <Folder size={48} className="text-primary" />
                  </motion.div>
                </div>

                {/* 悬停显示链接 */}
                <motion.div
                  initial={{ opacity: 0 }}
                  whileHover={{ opacity: 1 }}
                  className="absolute inset-0 bg-dark/80 backdrop-blur-sm flex items-center justify-center gap-4 opacity-0 group-hover:opacity-100 transition-opacity duration-300"
                >
                  {project.github && (
                    <motion.a
                      href={project.github}
                      target="_blank"
                      rel="noopener noreferrer"
                      whileHover={{ scale: 1.1 }}
                      whileTap={{ scale: 0.95 }}
                      className="p-3 bg-dark-card border border-dark-border rounded-lg hover:border-primary hover:text-primary transition-colors"
                      aria-label="查看 GitHub 代码"
                    >
                      <Github size={24} />
                    </motion.a>
                  )}
                  {project.demo && (
                    <motion.a
                      href={project.demo}
                      target="_blank"
                      rel="noopener noreferrer"
                      whileHover={{ scale: 1.1 }}
                      whileTap={{ scale: 0.95 }}
                      className="p-3 bg-dark-card border border-dark-border rounded-lg hover:border-primary hover:text-primary transition-colors"
                      aria-label="查看在线演示"
                    >
                      <ExternalLink size={24} />
                    </motion.a>
                  )}
                </motion.div>
              </div>

              {/* 项目名称 */}
              <h3 className="text-xl font-semibold mb-2 group-hover:text-primary transition-colors">
                {project.name}
              </h3>

              {/* 项目描述 */}
              <p className="text-text-secondary text-sm mb-4 flex-grow line-clamp-3">
                {project.description}
              </p>

              {/* 技术标签 */}
              <div className="flex flex-wrap gap-2 mb-4">
                {project.tags.map((tag) => (
                  <span key={tag} className="tech-tag text-xs">
                    {tag}
                  </span>
                ))}
              </div>

              {/* 底部链接（移动端始终显示） */}
              <div className="flex gap-3 pt-4 border-t border-dark-border md:hidden">
                {project.github && (
                  <a
                    href={project.github}
                    target="_blank"
                    rel="noopener noreferrer"
                    className="flex items-center gap-2 text-sm text-text-secondary hover:text-primary transition-colors"
                  >
                    <Github size={16} />
                    代码
                  </a>
                )}
                {project.demo && (
                  <a
                    href={project.demo}
                    target="_blank"
                    rel="noopener noreferrer"
                    className="flex items-center gap-2 text-sm text-text-secondary hover:text-primary transition-colors"
                  >
                    <ExternalLink size={16} />
                    演示
                  </a>
                )}
              </div>
            </motion.article>
          ))}
        </motion.div>

        {/* 查看更多按钮 */}
        <motion.div
          initial={{ opacity: 0, y: 20 }}
          whileInView={{ opacity: 1, y: 0 }}
          viewport={{ once: true }}
          transition={{ delay: 0.5 }}
          className="text-center mt-12"
        >
          <motion.a
            href="https://github.com"
            target="_blank"
            rel="noopener noreferrer"
            className="btn-outline inline-flex items-center gap-2"
            whileHover={{ scale: 1.05 }}
            whileTap={{ scale: 0.95 }}
          >
            <Github size={18} />
            在 GitHub 查看更多
          </motion.a>
        </motion.div>
      </div>
    </section>
  );
};

export default Projects;
