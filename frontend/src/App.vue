<template>
  <router-view />
</template>

<style>
/* 全局艺术字体配置 */
@import url('https://fonts.googleapis.com/css2?family=Ma+Shan+Zheng&family=Noto+Serif+SC:wght@400;700&display=swap');

/* 定义 CSS 变量 */
:root {
  --font-primary: 'Noto Serif SC', '楷体', 'KaiTi', 'STKaiti', serif;
  --font-artistic: 'Ma Shan Zheng', '草书', '行楷', cursive;
  --font-heading: 'Ma Shan Zheng', '华文行楷', 'STXingkai', cursive;
}

/* 全局字体应用 */
* {
  font-family: var(--font-primary);
}

h1, h2, h3, h4, h5, h6 {
  font-family: var(--font-heading);
  font-weight: 700;
}

/* 标题艺术字效果 */
.artistic-title {
  font-family: var(--font-heading);
  font-size: 2.5rem;
  background: linear-gradient(45deg, #667eea 0%, #764ba2 100%);
  -webkit-background-clip: text;
  -webkit-text-fill-color: transparent;
  background-clip: text;
  text-shadow: 2px 2px 4px rgba(0,0,0,0.1);
}

/* 卡片标题美化 */
.card-header {
  font-family: var(--font-heading);
  font-size: 1.3rem;
  color: #2d3748;
}

/* 按钮字体 */
.btn {
  font-family: var(--font-primary);
}

/* 表格字体 */
table {
  font-family: var(--font-primary);
}

/* 导航栏字体 */
.navbar {
  font-family: var(--font-heading);
}

/* 加载动画美化 */
.loading-container {
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  min-height: 400px;
}

.loading-spinner {
  width: 60px;
  height: 60px;
  border: 4px solid rgba(102, 126, 234, 0.1);
  border-top: 4px solid #667eea;
  border-radius: 50%;
  animation: spin 1s linear infinite;
  margin-bottom: 20px;
}

@keyframes spin {
  0% { transform: rotate(0deg); }
  100% { transform: rotate(360deg); }
}

.loading-text {
  font-family: var(--font-heading);
  font-size: 1.2rem;
  color: #667eea;
  animation: pulse 1.5s ease-in-out infinite;
}

@keyframes pulse {
  0%, 100% { opacity: 1; }
  50% { opacity: 0.5; }
}

/* 平滑滚动 */
html {
  scroll-behavior: smooth;
}

/* 链接艺术效果 */
a {
  text-decoration: none;
  transition: all 0.3s ease;
}

a:hover {
  text-shadow: 1px 1px 2px rgba(102, 126, 234, 0.3);
}
</style>
