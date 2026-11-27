import React, { useState } from 'react';
import { motion } from 'framer-motion';
import {
  Github,
  Twitter,
  Mail,
  Send,
  MapPin,
  Clock,
  CheckCircle,
} from 'lucide-react';

/**
 * 联系区组件
 * - 联系表单
 * - 社交媒体链接
 * - 位置和时区信息
 */
const Contact = () => {
  // 表单状态
  const [formData, setFormData] = useState({
    name: '',
    email: '',
    message: '',
  });
  const [isSubmitting, setIsSubmitting] = useState(false);
  const [isSubmitted, setIsSubmitted] = useState(false);

  // 处理输入变化
  const handleChange = (e) => {
    const { name, value } = e.target;
    setFormData((prev) => ({ ...prev, [name]: value }));
  };

  // 处理表单提交
  const handleSubmit = async (e) => {
    e.preventDefault();
    setIsSubmitting(true);

    // 模拟提交延迟
    await new Promise((resolve) => setTimeout(resolve, 1500));

    setIsSubmitting(false);
    setIsSubmitted(true);
    setFormData({ name: '', email: '', message: '' });

    // 3 秒后重置状态
    setTimeout(() => setIsSubmitted(false), 3000);
  };

  // 社交媒体链接
  const socialLinks = [
    {
      name: 'GitHub',
      icon: Github,
      href: 'https://github.com',
      color: '#333',
    },
    {
      name: 'Twitter',
      icon: Twitter,
      href: 'https://twitter.com',
      color: '#1da1f2',
    },
    {
      name: 'Email',
      icon: Mail,
      href: 'mailto:hello@example.com',
      color: '#0070f3',
    },
  ];

  // 动画配置
  const containerVariants = {
    hidden: { opacity: 0 },
    visible: {
      opacity: 1,
      transition: { staggerChildren: 0.1 },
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
    <section id="contact" className="py-20 relative">
      {/* 背景装饰 */}
      <div className="absolute inset-0 bg-gradient-to-t from-dark-lighter/30 to-transparent pointer-events-none" />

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
            联系<span className="text-gradient">我</span>
          </h2>
          <p className="text-text-secondary max-w-2xl mx-auto">
            有项目想法或合作机会？随时与我联系，我会尽快回复
          </p>
        </motion.div>

        <motion.div
          variants={containerVariants}
          initial="hidden"
          whileInView="visible"
          viewport={{ once: true }}
          className="grid lg:grid-cols-2 gap-12"
        >
          {/* 左侧：联系信息 */}
          <motion.div variants={itemVariants} className="space-y-8">
            {/* 位置信息 */}
            <div className="card">
              <div className="flex items-start gap-4">
                <div className="p-3 bg-primary/10 rounded-lg">
                  <MapPin className="text-primary" size={24} />
                </div>
                <div>
                  <h3 className="font-semibold mb-1">位置</h3>
                  <p className="text-text-secondary">中国 · 北京</p>
                  <p className="text-sm text-text-muted mt-1">
                    支持远程协作和混合办公
                  </p>
                </div>
              </div>
            </div>

            {/* 时区信息 */}
            <div className="card">
              <div className="flex items-start gap-4">
                <div className="p-3 bg-primary/10 rounded-lg">
                  <Clock className="text-primary" size={24} />
                </div>
                <div>
                  <h3 className="font-semibold mb-1">工作时间</h3>
                  <p className="text-text-secondary">
                    周一 - 周五, 9:00 - 18:00 (UTC+8)
                  </p>
                  <p className="text-sm text-text-muted mt-1">
                    通常在 24 小时内回复
                  </p>
                </div>
              </div>
            </div>

            {/* 社交媒体链接 */}
            <div>
              <h3 className="font-semibold mb-4">社交媒体</h3>
              <div className="flex gap-4">
                {socialLinks.map((social) => {
                  const Icon = social.icon;
                  return (
                    <motion.a
                      key={social.name}
                      href={social.href}
                      target="_blank"
                      rel="noopener noreferrer"
                      className="social-link"
                      whileHover={{ y: -4 }}
                      whileTap={{ scale: 0.95 }}
                      aria-label={social.name}
                    >
                      <Icon size={24} />
                    </motion.a>
                  );
                })}
              </div>
            </div>
          </motion.div>

          {/* 右侧：联系表单 */}
          <motion.div variants={itemVariants}>
            <form onSubmit={handleSubmit} className="card">
              {/* 姓名 */}
              <div className="mb-6">
                <label
                  htmlFor="name"
                  className="block text-sm font-medium mb-2"
                >
                  姓名
                </label>
                <input
                  type="text"
                  id="name"
                  name="name"
                  value={formData.name}
                  onChange={handleChange}
                  required
                  className="input-field"
                  placeholder="您的姓名"
                />
              </div>

              {/* 邮箱 */}
              <div className="mb-6">
                <label
                  htmlFor="email"
                  className="block text-sm font-medium mb-2"
                >
                  邮箱
                </label>
                <input
                  type="email"
                  id="email"
                  name="email"
                  value={formData.email}
                  onChange={handleChange}
                  required
                  className="input-field"
                  placeholder="your@email.com"
                />
              </div>

              {/* 消息 */}
              <div className="mb-6">
                <label
                  htmlFor="message"
                  className="block text-sm font-medium mb-2"
                >
                  消息
                </label>
                <textarea
                  id="message"
                  name="message"
                  value={formData.message}
                  onChange={handleChange}
                  required
                  rows={5}
                  className="input-field resize-none"
                  placeholder="请描述您的项目或想法..."
                />
              </div>

              {/* 提交按钮 */}
              <motion.button
                type="submit"
                disabled={isSubmitting || isSubmitted}
                className={`w-full btn-primary flex items-center justify-center gap-2 ${
                  isSubmitted ? 'bg-green-600 hover:bg-green-600' : ''
                }`}
                whileHover={!isSubmitting && !isSubmitted ? { scale: 1.02 } : {}}
                whileTap={!isSubmitting && !isSubmitted ? { scale: 0.98 } : {}}
              >
                {isSubmitting ? (
                  <>
                    <motion.div
                      animate={{ rotate: 360 }}
                      transition={{
                        duration: 1,
                        repeat: Infinity,
                        ease: 'linear',
                      }}
                      className="w-5 h-5 border-2 border-white border-t-transparent rounded-full"
                    />
                    发送中...
                  </>
                ) : isSubmitted ? (
                  <>
                    <CheckCircle size={20} />
                    发送成功！
                  </>
                ) : (
                  <>
                    <Send size={18} />
                    发送消息
                  </>
                )}
              </motion.button>
            </form>
          </motion.div>
        </motion.div>
      </div>
    </section>
  );
};

export default Contact;
