# -*- coding: utf-8 -*-
"""Build the revised TIM Lab site."""

from pathlib import Path

import tim_sections_a as A
import tim_sections_b as B

SRC = Path(r"D:\UserData\zhuomian\STM32F1\tim-learning-guide")
OUT = Path("docs/TIM定时器实验室")
BUILD = Path("docs/TIM_build")

OUT.mkdir(parents=True, exist_ok=True)

V2_CSS = (BUILD / "tim-v2.css").read_text(encoding="utf-8")
BASE_CSS = (SRC / "styles.css").read_text(encoding="utf-8")
(OUT / "styles.css").write_text(BASE_CSS + "\n\n" + V2_CSS, encoding="utf-8")

APP = (SRC / "app.js").read_text(encoding="utf-8")
OLD_COPY = '''$$(".copy-button").forEach((button) => {
    button.addEventListener("click", async () => {
      const group = button.closest(".code-comparison");
      const code = $(".tab-panel.active pre code", group);
      const original = button.textContent;
      try {
        await copyText(code.textContent);
        button.textContent = "已复制";
      } catch {
        button.textContent = "复制失败";
      }
      window.setTimeout(() => { button.textContent = original; }, 1600);
    });
  });'''
NEW_COPY = '''$$(".copy-button").forEach((button) => {
    button.addEventListener("click", async () => {
      const card = button.closest(".code-card");
      const group = button.closest(".code-comparison");
      const code = card ? $("pre code", card) : group ? $(".tab-panel.active pre code", group) : null;
      if (!code) return;
      const original = button.textContent;
      try {
        await copyText(code.textContent);
        button.textContent = "已复制";
      } catch {
        button.textContent = "复制失败";
      }
      window.setTimeout(() => { button.textContent = original; }, 1600);
    });
  });'''
if OLD_COPY not in APP:
    raise SystemExit("copy handler block not found in app.js")
APP = APP.replace(OLD_COPY, NEW_COPY)
(OUT / "app.js").write_text(APP, encoding="utf-8")

SIDEBAR = '''
<aside class="sidebar" id="sidebar" aria-label="章节目录">
  <div class="sidebar-inner">
    <p class="sidebar-label">学习路径</p>
    <nav>
      <a class="nav-link" href="#map"><span>00</span>学习地图</a>
      <a class="nav-link" href="#basics"><span>01</span>TIM 是什么</a>
      <a class="nav-link" href="#calculator"><span>02</span>时基与计算</a>
      <a class="nav-link" href="#interrupt"><span>03</span>定时中断</a>
      <a class="nav-link" href="#pwm"><span>04</span>PWM 输出</a>
      <a class="nav-link" href="#capture"><span>05</span>输入捕获</a>
      <a class="nav-link" href="#encoder"><span>06</span>编码器接口</a>
      <a class="nav-link" href="#migration"><span>07</span>F103 → F407</a>
      <a class="nav-link" href="#pid"><span>08</span>PID 闭环</a>
      <a class="nav-link" href="#debug"><span>09</span>调试验收</a>
    </nav>
    <div class="sidebar-note">
      <span class="status-dot"></span>
      <p>每一节都有<br><strong>可复制代码</strong><br>F103 SPL / F407 HAL 对照</p>
    </div>
  </div>
</aside>
'''

HERO = '''
<section class="hero section-anchor" id="overview">
  <div class="hero-grid" aria-hidden="true"></div>
  <div class="hero-content">
    <p class="eyebrow light">STM32 TIM · 代码驱动版</p>
    <h1>先把时间变成数字，<br><span>再把数字变成控制。</span></h1>
    <p class="hero-lead">不只告诉你寄存器怎么填：每一节都给出<strong>可运行代码、真实工程出处、参数计算和验证方法</strong>。先跑通一个 10 ms 心跳，再一步步走到 PWM、输入捕获、编码器和 PID。</p>
    <div class="hero-actions">
      <a class="button primary" href="#map">先看核心模型</a>
      <a class="button ghost" href="#interrupt">直接看定时中断代码</a>
    </div>
  </div>
  <div class="hero-instrument" aria-label="TIM 核心寄存器与四种用途">
    <div class="instrument-head">
      <span>TIM CORE / REGISTERS</span>
      <span class="live-label"><i></i>READY</span>
    </div>
    <div class="loop-visual">
      <div class="loop-node accent"><small>PSC</small><strong>7200-1</strong><span>数多快</span></div>
      <div class="loop-arrow">→</div>
      <div class="loop-node"><small>CNT</small><strong>0…ARR</strong><span>当前计数</span></div>
      <div class="loop-arrow">→</div>
      <div class="loop-node"><small>ARR / CCR</small><strong>100 / 50</strong><span>到点 / 翻转</span></div>
    </div>
    <div class="feedback-line">
      <span>四种出口</span><i></i><span>中断</span><i></i><strong>PWM · 捕获 · 编码器</strong>
    </div>
    <div class="instrument-foot"><span>F103C8 · 72 MHz</span><span>F407 · 84 MHz</span></div>
  </div>
</section>
'''

HEAD = '''<!doctype html>
<html lang="zh-CN">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <meta name="theme-color" content="#0b1720">
  <meta name="description" content="STM32 TIM 定时器代码详解：时基计算、定时中断、PWM、输入捕获、编码器接口、F103 SPL 到 F407 HAL 迁移与 PID 闭环。每节都有可复制代码和验证方法。">
  <title>TIM 定时器实验室｜从计数到闭环（代码详解版）</title>
  <link rel="icon" href="data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 64 64'%3E%3Crect width='64' height='64' rx='14' fill='%230b1720'/%3E%3Cpath d='M9 37h10V22h11v25h11V16h14' fill='none' stroke='%2338d6c4' stroke-width='5' stroke-linejoin='round'/%3E%3C/svg%3E">
  <link rel="stylesheet" href="styles.css">
</head>
<body>
  <a class="skip-link" href="#main-content">跳到正文</a>
  <div class="reading-progress" aria-hidden="true"><span id="reading-progress-bar"></span></div>

  <header class="topbar">
    <a class="brand" href="#overview" aria-label="TIM Lab 首页">
      <svg viewBox="0 0 36 36" aria-hidden="true"><path d="M3 21h6V11h6v17h6V6h12"/></svg>
      <span>TIM<span class="brand-dot">·</span>LAB</span>
    </a>
    <div class="topbar-meta">
      <span class="board-badge">F103 SPL</span>
      <span class="badge-connector">×</span>
      <span class="board-badge">F407 HAL</span>
    </div>
    <button class="menu-button" id="menu-button" type="button" aria-expanded="false" aria-controls="sidebar" aria-label="打开章节目录">
      <span></span><span></span><span></span>
    </button>
  </header>

  <div class="page-shell">
'''

FOOTER = '''
      <footer class="site-footer">
        <span>TIM·LAB / STM32 ENGINEERING NOTES · CODE EDITION</span>
        <p>基于本地 STM32F103 工程 6-1～6-8 与 PID 工程整理 · F407 部分为 HAL+CubeMX 迁移示例 · 参数请以你的时钟树和硬件为准</p>
      </footer>
    </main>
  </div>
  <script src="app.js"></script>
</body>
</html>
'''

SECTIONS = "".join([
    A.sec_map(), A.sec_basics(), A.sec_calculator(), A.sec_interrupt(), A.sec_pwm(),
    B.sec_capture(), B.sec_encoder(), B.sec_migration(), B.sec_pid(), B.sec_debug(),
])

INDEX = HEAD + SIDEBAR + '<div class="sidebar-scrim" id="sidebar-scrim" aria-hidden="true"></div>\n<main id="main-content">\n' + HERO + SECTIONS + FOOTER
(OUT / "index.html").write_text(INDEX, encoding="utf-8")
print(f"wrote {OUT/'index.html'} ({len(INDEX):,} chars)")
print(f"wrote {OUT/'styles.css'} ({len(BASE_CSS)+len(V2_CSS):,} chars)")
print(f"wrote {OUT/'app.js'} ({len(APP):,} chars)")
