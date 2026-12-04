(() => {
  "use strict";

  /* =========================================================================
     0. 工具
     ========================================================================= */
  const $ = (sel, root = document) => root.querySelector(sel);
  const $$ = (sel, root = document) => [...root.querySelectorAll(sel)];
  const clamp = (v, a, b) => (v < a ? a : v > b ? b : v);
  const fmt = (v, digits = 1) => {
    if (!Number.isFinite(v)) return "—";
    const s = Math.abs(v) >= 100 ? v.toFixed(0) : v.toFixed(digits);
    return /^-?0(\.0+)?$/.test(s) ? "0" : s;
  };

  /* =========================================================================
     1. 页面外壳
     ========================================================================= */
  const menuButton = $("#menu-button");
  const sidebar = $("#sidebar");
  const scrim = $("#sidebar-scrim");

  function setMenu(open) {
    if (!sidebar || !menuButton) return;
    sidebar.classList.toggle("open", open);
    scrim?.classList.toggle("visible", open);
    menuButton.setAttribute("aria-expanded", String(open));
    menuButton.setAttribute("aria-label", open ? "关闭章节目录" : "打开章节目录");
  }
  menuButton?.addEventListener("click", () => setMenu(menuButton.getAttribute("aria-expanded") !== "true"));
  scrim?.addEventListener("click", () => setMenu(false));
  $$(".nav-link").forEach((l) => l.addEventListener("click", () => setMenu(false)));
  document.addEventListener("keydown", (e) => { if (e.key === "Escape") setMenu(false); });
  window.addEventListener("resize", () => { if (window.innerWidth > 940) setMenu(false); });

  const navLinks = $$(".nav-link");
  const sections = navLinks.map((l) => document.querySelector(l.getAttribute("href"))).filter(Boolean);
  const progressBar = $("#reading-progress-bar");
  let ticking = false;

  function updateScrollState() {
    const top = window.scrollY;
    const max = document.documentElement.scrollHeight - window.innerHeight;
    if (progressBar) progressBar.style.width = `${max > 0 ? Math.min(100, (top / max) * 100) : 0}%`;
    if (!sections.length) { ticking = false; return; }
    let current = sections[0];
    sections.forEach((s) => { if (s.getBoundingClientRect().top <= 170) current = s; });
    if (max - top < 24) current = sections[sections.length - 1];
    navLinks.forEach((link) => {
      const active = link.getAttribute("href") === `#${current.id}`;
      link.classList.toggle("active", active);
      if (active) link.setAttribute("aria-current", "location");
      else link.removeAttribute("aria-current");
    });
    ticking = false;
  }
  window.addEventListener("scroll", () => {
    if (!ticking) { window.requestAnimationFrame(updateScrollState); ticking = true; }
  }, { passive: true });
  updateScrollState();

  function activateTab(button, moveFocus = false) {
    const group = button.closest("[data-tab-group]");
    if (!group) return;
    $$(".tab", group).forEach((tab) => {
      const selected = tab === button;
      tab.classList.toggle("active", selected);
      tab.setAttribute("aria-selected", String(selected));
      tab.tabIndex = selected ? 0 : -1;
      const panel = document.getElementById(tab.dataset.tabTarget);
      if (panel) { panel.classList.toggle("active", selected); panel.hidden = !selected; }
    });
    if (moveFocus) button.focus();
  }
  $$(".tab").forEach((button) => {
    button.addEventListener("click", () => activateTab(button));
    button.addEventListener("keydown", (event) => {
      const tabs = $$(".tab", button.closest("[data-tab-group]"));
      const index = tabs.indexOf(button);
      let next = null;
      if (event.key === "ArrowRight") next = (index + 1) % tabs.length;
      if (event.key === "ArrowLeft") next = (index - 1 + tabs.length) % tabs.length;
      if (event.key === "Home") next = 0;
      if (event.key === "End") next = tabs.length - 1;
      if (next !== null) { event.preventDefault(); activateTab(tabs[next], true); }
    });
  });

  async function copyText(text) {
    try {
      if (navigator.clipboard && window.isSecureContext) { await navigator.clipboard.writeText(text); return; }
    } catch { /* 回退 */ }
    const ta = document.createElement("textarea");
    ta.value = text;
    ta.style.cssText = "position:fixed;top:0;left:0;opacity:0";
    document.body.appendChild(ta);
    ta.select();
    const ok = document.execCommand("copy");
    ta.remove();
    if (!ok) throw new Error("copy failed");
  }
  $$(".copy-button").forEach((button) => {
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
        const range = document.createRange();
        range.selectNodeContents(code);
        const sel = window.getSelection();
        sel.removeAllRanges();
        sel.addRange(range);
        button.textContent = "已选中";
      }
      setTimeout(() => { button.textContent = original; }, 1600);
    });
  });

  /* =========================================================================
     2. 图表
     ========================================================================= */
  class Chart {
    constructor(canvas) {
      this.canvas = canvas;
      this.ctx = canvas.getContext("2d");
      this.w = 1; this.h = 1;
      this.resize();
    }
    resize() {
      const rect = this.canvas.getBoundingClientRect();
      const dpr = Math.min(2, window.devicePixelRatio || 1);
      this.w = Math.max(1, Math.round(rect.width));
      this.h = Math.max(1, Math.round(rect.height));
      this.canvas.width = Math.round(this.w * dpr);
      this.canvas.height = Math.round(this.h * dpr);
      this.ctx.setTransform(dpr, 0, 0, dpr, 0, 0);
    }
    clear() {
      this.ctx.clearRect(0, 0, this.w, this.h);
      this.ctx.fillStyle = "#0a171e";
      this.ctx.fillRect(0, 0, this.w, this.h);
    }
    grid(x0, y0, x1, y1, rows, cols) {
      const { ctx } = this;
      ctx.save();
      ctx.strokeStyle = "#16303a";
      ctx.lineWidth = 1;
      ctx.beginPath();
      for (let i = 0; i <= rows; i += 1) {
        const y = Math.round(y0 + ((y1 - y0) * i) / rows) + 0.5;
        ctx.moveTo(x0, y); ctx.lineTo(x1, y);
      }
      for (let i = 0; i <= cols; i += 1) {
        const x = Math.round(x0 + ((x1 - x0) * i) / cols) + 0.5;
        ctx.moveTo(x, y0); ctx.lineTo(x, y1);
      }
      ctx.stroke();
      ctx.restore();
    }
    label(text, x, y, align = "right", color = "#6f8f98") {
      const { ctx } = this;
      ctx.save();
      ctx.fillStyle = color;
      ctx.font = "10px ui-monospace, 'Cascadia Code', Consolas, monospace";
      ctx.textAlign = align;
      ctx.textBaseline = "middle";
      ctx.fillText(text, x, y);
      ctx.restore();
    }
    line(points, color, width, dash, alpha = 1) {
      if (points.length < 2) return;
      const { ctx } = this;
      ctx.save();
      ctx.globalAlpha = alpha;
      ctx.strokeStyle = color;
      ctx.lineWidth = width;
      ctx.lineJoin = "round";
      ctx.lineCap = "round";
      if (dash) ctx.setLineDash(dash);
      ctx.beginPath();
      points.forEach(([x, y], i) => (i ? ctx.lineTo(x, y) : ctx.moveTo(x, y)));
      ctx.stroke();
      ctx.restore();
    }

    drawResponse(history, view, cfg, ghost) {
      const { ctx, w, h } = this;
      this.clear();
      const x0 = 46, x1 = w - 44, y0 = 12, y1 = h - 22;
      if (x1 - x0 < 20 || y1 - y0 < 20) return;

      const tEnd = view.tEnd;
      const span = Math.min(view.window, Math.max(0.5, tEnd));
      const tStart = Math.max(0, tEnd - span);
      const X = (t) => x0 + ((t - tStart) / span) * (x1 - x0);
      const visible = history.filter((s) => s.t >= tStart);

      const vals = [0];
      visible.forEach((s) => vals.push(s.target, s.actual));
      let lo = Math.min(...vals), hi = Math.max(...vals);
      if (hi - lo < 1e-6) hi = lo + 1;
      const pad = (hi - lo) * 0.12;
      lo -= pad; hi += pad;
      const Y = (v) => y1 - ((v - lo) / (hi - lo)) * (y1 - y0);

      this.grid(x0, y0, x1, y1, 4, 5);
      this.label(fmt(hi, 0), x0 - 6, Y(hi) + 5);
      this.label("0", x0 - 6, Y(0), "right", "#4f6b76");
      this.label(fmt(lo, 0), x0 - 6, Y(lo) - 3);

      const oMax = Math.max(1, cfg.outMax);
      const OY = (v) => y1 - ((clamp(v, -oMax, oMax) + oMax) / (2 * oMax)) * (y1 - y0);
      this.label(`+${fmt(oMax, 0)}`, x1 + 7, y0 + 5, "left", "#8a6353");
      this.label(`-${fmt(oMax, 0)}`, x1 + 7, y1 - 3, "left", "#8a6353");

      if (lo < 0 && hi > 0) this.line([[x0, Y(0)], [x1, Y(0)]], "#22424e", 1, [3, 3]);

      if (visible.length > 1) {
        const grad = ctx.createLinearGradient(0, y0, 0, y1);
        grad.addColorStop(0, "rgba(56,214,196,.18)");
        grad.addColorStop(1, "rgba(56,214,196,0)");
        ctx.save();
        ctx.beginPath();
        ctx.moveTo(X(visible[0].t), Y(0));
        visible.forEach((s) => ctx.lineTo(X(s.t), Y(s.actual)));
        ctx.lineTo(X(visible[visible.length - 1].t), Y(0));
        ctx.closePath();
        ctx.fillStyle = grad;
        ctx.fill();
        ctx.restore();
      }

      if (ghost && ghost.length > 1) {
        this.line(ghost.filter((s) => s.t >= tStart).map((s) => [X(s.t), Y(s.actual)]), "#6f8f98", 1.6, [4, 4], 0.9);
      }

      const targetPts = [];
      let lastT = null;
      visible.forEach((s) => {
        const x = X(s.t);
        if (lastT !== null) targetPts.push([x, Y(lastT)]);
        targetPts.push([x, Y(s.target)]);
        lastT = s.target;
      });
      this.line(targetPts, "#9db4be", 1.3, [5, 4]);
      this.line(visible.map((s) => [X(s.t), OY(s.out)]), "#ffb08c", 1.4, null, 0.9);
      this.line(visible.map((s) => [X(s.t), Y(s.actual)]), "#38d6c4", 2.2);

      const now = visible[visible.length - 1];
      if (now) {
        ctx.save();
        ctx.fillStyle = "#38d6c4";
        ctx.beginPath();
        ctx.arc(X(now.t), Y(now.actual), 3, 0, Math.PI * 2);
        ctx.fill();
        ctx.strokeStyle = "rgba(56,214,196,.35)";
        ctx.lineWidth = 4;
        ctx.stroke();
        ctx.restore();
      }
      this.label(`${span.toFixed(1)} s`, x1, y1 + 12, "right", "#5c7a85");
      this.label("0", x0, y1 + 12, "left", "#5c7a85");
    }

    drawTerms(history, view, ghost) {
      const { ctx, w, h } = this;
      this.clear();
      const x0 = 46, x1 = w - 12, y0 = 8, y1 = h - 16;
      if (x1 - x0 < 20 || y1 - y0 < 16) return;

      const tEnd = view.tEnd;
      const span = Math.min(view.window, Math.max(0.5, tEnd));
      const tStart = Math.max(0, tEnd - span);
      const X = (t) => x0 + ((t - tStart) / span) * (x1 - x0);
      const visible = history.filter((s) => s.t >= tStart);

      const abs = [];
      visible.forEach((s) => abs.push(Math.abs(s.p), Math.abs(s.i), Math.abs(s.d)));
      abs.sort((a, b) => a - b);
      const q = abs.length ? abs[Math.floor(abs.length * 0.9)] : 1;
      const m = Math.max(1, q * 1.35);
      const Y = (v) => (y0 + y1) / 2 - (clamp(v, -m, m) / m) * ((y1 - y0) / 2);

      this.grid(x0, y0, x1, y1, 2, 5);
      this.line([[x0, Y(0)], [x1, Y(0)]], "#2a4a57", 1, null);
      if (ghost) {
        this.line(ghost.filter((s) => s.t >= tStart).map((s) => [X(s.t), Y(s.d)]), "#6f8f98", 1, [3, 3], 0.7);
      }
      this.line(visible.map((s) => [X(s.t), Y(s.p)]), "#6aa2ff", 1.8, null, 0.95);
      this.line(visible.map((s) => [X(s.t), Y(s.i)]), "#ff9a5c", 1.8, null, 0.95);
      this.line(visible.map((s) => [X(s.t), Y(s.d)]), "#b49cff", 1.8, null, 0.95);
      this.label(fmt(m, 0), x0 - 6, y0 + 5, "right", "#5c7a85");
      this.label(`-${fmt(m, 0)}`, x0 - 6, y1 - 4, "right", "#5c7a85");
    }
  }

  /* =========================================================================
     3. 控制器（与源码逐条对应）
     ========================================================================= */
  class Controller {
    constructor() { this.reset(); }
    reset() {
      this.integral = 0; this.lastError = 0; this.prevError = 0;
      this.lastActual = 0; this.lastD = 0; this.out = 0;
    }
    update(cfg, target, actual) {
      const { kp, ki, kd, flags, outMin, outMax, mode } = cfg;
      const error = target - actual;
      const dz = flags.deadzone || 0;

      if (ki === 0) {
        this.integral = 0;
      } else {
        let integrate = true;
        if (flags.separation && Math.abs(error) >= flags.separation) integrate = false;
        if (integrate) {
          let inc = error;
          if (flags.variable) inc = error / (flags.variable * Math.abs(error) + 1);
          this.integral += inc;
          if (flags.clamp) this.integral = clamp(this.integral, -flags.clamp, flags.clamp);
        } else {
          this.integral = 0;
        }
      }

      let d;
      if (flags.dFirst) d = -kd * (actual - this.lastActual);
      else if (typeof flags.incomplete === "number") d = (1 - flags.incomplete) * kd * (error - this.lastError) + flags.incomplete * this.lastD;
      else d = kd * (error - this.lastError);
      this.lastD = d;

      let p, i;
      if (mode === "incremental") {
        p = kp * (error - this.lastError);
        i = ki * error;
        d = kd * (error - 2 * this.lastError + this.prevError);
        this.out += p + i + d;
      } else {
        p = kp * error;
        i = ki * this.integral;
        this.out = p + i + d;
      }

      if (dz && Math.abs(error) < dz) this.out = 0;
      if (flags.offset && Math.abs(error) >= dz) {
        if (this.out > 0) this.out += flags.offset;
        else if (this.out < 0) this.out -= flags.offset;
      }
      this.out = clamp(this.out, outMin, outMax);

      this.prevError = this.lastError;
      this.lastError = error;
      this.lastActual = actual;
      return { p, i, d, out: this.out, error, integral: this.integral };
    }
  }

  /* =========================================================================
     4. 被控对象
     ========================================================================= */
  class Plant {
    constructor(opts) { this.opts = opts; this.u = 0; this.reset(); }
    reset() { this.v = 0; this.x = 0; this.u = 0; this.stalled = false; this.dist = 0; }
    step(dt) {
      const { gain, tau, startDeadband = 0 } = this.opts;
      let u = this.u;
      if (startDeadband) u = Math.sign(u) * Math.max(0, Math.abs(u) - startDeadband);
      if (this.stalled) { this.v = 0; return; }
      this.v += ((gain * u + this.dist - this.v) / tau) * dt;
      this.x += this.v * dt;
    }
  }

  /* =========================================================================
     5. 算法变体
     ========================================================================= */
  const VARIANTS = {
    base:       { label: "基准 PID",   flags: {} },
    position:   { label: "位置式",     flags: {} },
    incremental:{ label: "增量式",     flags: {} },
    clamp:      { label: "积分限幅",   flags: { clamp: 1600 } },
    separation: { label: "积分分离",   flags: { separation: 50 } },
    variable:   { label: "变速积分",   flags: { variable: 0.05 } },
    dFirst:     { label: "微分先行",   flags: { dFirst: true } },
    incomplete: { label: "不完全微分", flags: { incomplete: 0.9 } },
    deadzone:   { label: "输入死区",   flags: { deadzone: 5 } },
    offset:     { label: "输出偏移",   flags: { offset: 6 } },
    deadzoneOffset: { label: "死区+偏移", flags: { deadzone: 5, offset: 6 } }
  };

  /* =========================================================================
     6. 仿真配置（数值经离线仿真确定：超调、静差、收敛时间都可见）
     ========================================================================= */
  const SIMS = {
    "p-only": {
      plant: "speed", target: 80, window: 5.5,
      gain: 1.5, tau: 0.45, startDeadband: 2,
      outMax: 100,
      sliders: [{ key: "kp", label: "Kp 比例", min: 0, max: 3, step: 0.02, value: 0.9, cls: "p" }],
      variant: "position", variants: [],
      actions: ["reverse", "disturb", "reset"],
      readouts: ["error", "actual", "out", "stead"],
      legend: ["target", "actual", "output", "terms"],
      note: "只有比例：误差 × Kp 直接变成 PWM。Kp 越大静差越小，但永远差一点。"
    },
    "position-pid": {
      plant: "speed", target: 80, window: 5.5,
      gain: 1.5, tau: 0.45, startDeadband: 2,
      outMax: 100,
      sliders: [
        { key: "kp", label: "Kp 比例", min: 0, max: 3, step: 0.02, value: 1.2, cls: "p" },
        { key: "ki", label: "Ki 积分", min: 0, max: 0.3, step: 0.002, value: 0.08, cls: "i", digits: 3 },
        { key: "kd", label: "Kd 微分", min: 0, max: 8, step: 0.05, value: 0.5, cls: "d" }
      ],
      variant: "position",
      variants: [],
      presets: [
        { label: "只有 P", kp: 1.2, ki: 0, kd: 0 },
        { label: "加 I 消静差", kp: 1.2, ki: 0.08, kd: 0 },
        { label: "I 太猛", kp: 1.2, ki: 0.25, kd: 0 },
        { label: "标准组", kp: 1.2, ki: 0.08, kd: 0.5 }
      ],
      actions: ["reverse", "disturb", "freeze", "reset"],
      readouts: ["error", "integral", "out", "over"],
      legend: ["target", "actual", "output", "terms"],
      note: "先点「只有 P」看静差，再点「加 I」把静差抹掉，最后点「I 太猛」看超调和来回摆动。"
    },
    "increment-compare": {
      plant: "speed", target: 80, window: 5.5,
      gain: 1.5, tau: 0.45, startDeadband: 2,
      outMax: 100,
      sliders: [
        { key: "kp", label: "Kp 比例", min: 0, max: 3, step: 0.02, value: 1.2, cls: "p" },
        { key: "ki", label: "Ki 积分", min: 0, max: 0.3, step: 0.002, value: 0.08, cls: "i", digits: 3 },
        { key: "kd", label: "Kd 微分", min: 0, max: 8, step: 0.05, value: 1, cls: "d" }
      ],
      variant: "incremental",
      variants: ["position", "incremental"],
      actions: ["reverse", "disturb", "freeze", "reset"],
      readouts: ["error", "delta", "out", "over"],
      legend: ["target", "actual", "output", "terms"],
      note: "点「冻结对照」留住当前曲线，再切另一种算法：同一组参数，增量式不会把积分憋到饱和。"
    },
    "integral-lab": {
      plant: "speed", target: 100, window: 6.5,
      gain: 1.5, tau: 0.45, startDeadband: 2,
      outMax: 100,
      sliders: [
        { key: "kp", label: "Kp 比例", min: 0, max: 3, step: 0.02, value: 1, cls: "p" },
        { key: "ki", label: "Ki 积分", min: 0, max: 0.3, step: 0.002, value: 0.04, cls: "i", digits: 3 },
        { key: "kd", label: "Kd 微分", min: 0, max: 8, step: 0.05, value: 0.5, cls: "d" }
      ],
      variant: "base",
      variants: ["base", "clamp", "separation", "variable"],
      script: [{ t: 2, type: "stall", duration: 1.5 }],
      actions: ["stall", "reverse", "freeze", "reset"],
      readouts: ["error", "integral", "out", "stead"],
      legend: ["target", "actual", "output", "terms"],
      note: "模拟里第 2 秒会自动堵转 1.5 秒。先看基准的积分怎么憋大、解除后怎么冲过头，再切换三种改法。"
    },
    "derivative-lab": {
      plant: "position", target: 300, window: 6.5,
      gain: 1.5, tau: 0.13, startDeadband: 4,
      outMax: 100,
      sliders: [
        { key: "kp", label: "Kp 比例", min: 0, max: 3, step: 0.02, value: 1.2, cls: "p" },
        { key: "ki", label: "Ki 积分", min: 0, max: 0.02, step: 0.0002, value: 0, cls: "i", digits: 4 },
        { key: "kd", label: "Kd 微分", min: 0, max: 10, step: 0.1, value: 3, cls: "d" }
      ],
      variant: "base",
      variants: ["base", "dFirst", "incomplete"],
      script: [{ t: 3, type: "target", value: 360 }],
      actions: ["reverse", "noise", "freeze", "reset"],
      readouts: ["error", "deriv", "out", "over"],
      legend: ["target", "actual", "output", "terms"],
      note: "第 3 秒目标从 300 跳到 360，专门看下方 D 项那一下。基准的 D 会打出一个尖峰，微分先行几乎为零。"
    },
    "deadzone-lab": {
      plant: "position", target: 160, window: 5.5,
      gain: 1.5, tau: 0.13, startDeadband: 2,
      outMax: 100,
      sliders: [
        { key: "kp", label: "Kp 比例", min: 0, max: 3, step: 0.02, value: 1.5, cls: "p" },
        { key: "ki", label: "Ki 积分", min: 0, max: 0.02, step: 0.0002, value: 0, cls: "i", digits: 4 },
        { key: "kd", label: "Kd 微分", min: 0, max: 10, step: 0.1, value: 0.5, cls: "d" }
      ],
      variant: "base",
      variants: ["base", "deadzone", "offset", "deadzoneOffset"],
      noiseOn: true,
      actions: ["reverse", "noise", "freeze", "reset"],
      readouts: ["error", "out", "stead", "over"],
      legend: ["target", "actual", "output", "terms"],
      note: "带测量噪声运行：||e|| 小于 5 时死区把输出直接清零，电机就不会在目标附近来回微调；偏移则帮它迈过启动门槛。"
    }
  };

  /* =========================================================================
     7. 仿真器
     ========================================================================= */
  const READ_LABEL = {
    error: "误差 e", actual: "实际值", out: "输出 Out", integral: "积分 Σe",
    delta: "增量 ΔOut", over: "超调", stead: "静差", deriv: "D 项"
  };

  class Sim {
    constructor(card, type, cfg) {
      this.card = card;
      this.type = type;
      this.cfg = cfg;
      this.plant = new Plant(cfg);
      this.ctrl = new Controller();
      this.state = {};
      (cfg.sliders || []).forEach((s) => { this.state[s.key] = s.value; });
      const variantId = card.dataset.variant || cfg.variant;
      this.variant = variantId;
      this.flags = { ...(VARIANTS[variantId]?.flags || {}) };
      this.mode = variantId === "incremental" ? "incremental" : "position";

      this.target = cfg.target;
      this.baseTarget = cfg.target;
      this.time = 0;
      this.acc = 0;
      this.nextTick = 0;
      this.history = [];
      this.ghost = null;
      this.ghostBase = 0;
      this.running = true;
      this.noise = false;
      this.scriptIndex = 0;
      this.stallUntil = 0;
      this.disturbUntil = 0;

      this.chart = new Chart($('[data-role="response"]', card));
      this.termsChart = new Chart($('[data-role="terms"]', card));
      this.seen = false;

      this.buildUI();
      this.bindActions();
      this.live = $(".sim-live", card);
      this.updateLive();

      if (cfg.noiseOn) {
        const noiseBtn = $('[data-action="noise"]', card);
        if (noiseBtn) this.action("noise", noiseBtn);
      }

      this.ro = new ResizeObserver(() => {
        this.chart.resize();
        this.termsChart.resize();
        this.draw();
      });
      this.ro.observe($(".sim-stage", card));
    }

    buildUI() {
      const controls = $('[data-role="controls"]', this.card);
      const legendBox = $('[data-role="legend"]', this.card);
      if (!controls) return;

      (this.cfg.sliders || []).forEach((s) => {
        const digits = s.digits ?? 2;
        const row = document.createElement("div");
        row.className = "control-row";
        row.innerHTML = `
          <label class="control-label" for="${this.type}-${s.key}">${s.label}</label>
          <span class="control-value" data-val="${s.key}">${this.state[s.key].toFixed(digits)}</span>
          <input type="range" class="${s.cls || ""}" id="${this.type}-${s.key}" data-param="${s.key}"
                 min="${s.min}" max="${s.max}" step="${s.step}" value="${this.state[s.key]}">`;
        controls.appendChild(row);
        const input = $("input", row);
        input.addEventListener("input", () => {
          this.state[s.key] = Number(input.value);
          $(`[data-val="${s.key}"]`, this.card).textContent = Number(input.value).toFixed(digits);
          $$(".preset-chip", this.card).forEach((b) => b.classList.remove("active"));
        });
      });

      const variantList = this.cfg.variants || [];
      if (variantList.length) {
        const seg = document.createElement("div");
        seg.className = "seg";
        seg.setAttribute("role", "group");
        seg.setAttribute("aria-label", "算法切换");
        variantList.forEach((id) => {
          const b = document.createElement("button");
          b.type = "button";
          b.dataset.variant = id;
          b.className = id === this.variant ? "active" : "";
          b.textContent = VARIANTS[id].label;
          b.addEventListener("click", () => this.setVariant(id));
          seg.appendChild(b);
        });
        controls.appendChild(seg);
      }

      if (this.cfg.presets) {
        const wrap = document.createElement("div");
        wrap.className = "sim-actions";
        wrap.style.cssText = "border-top:1px solid #1d333d;padding-top:10px";
        this.cfg.presets.forEach((p) => {
          const b = document.createElement("button");
          b.type = "button";
          b.className = "preset-chip";
          b.textContent = p.label;
          b.addEventListener("click", () => this.applyPreset(p, b));
          wrap.appendChild(b);
        });
        controls.appendChild(wrap);
      }

      const acts = document.createElement("div");
      acts.className = "sim-actions";
      const actionLabel = {
        reverse: "反向目标", disturb: "加负载", stall: "堵转 1.5s",
        noise: "加测量噪声", freeze: "冻结对照", reset: "重新开始"
      };
      const actionList = this.cfg.actions || [];
      actionList.forEach((a) => {
        const b = document.createElement("button");
        b.type = "button";
        b.dataset.action = a;
        b.textContent = actionLabel[a] || a;
        if (a === "stall") b.classList.add("hot");
        acts.appendChild(b);
      });
      const pause = document.createElement("button");
      pause.type = "button";
      pause.dataset.action = "pause";
      pause.textContent = "暂停";
      acts.appendChild(pause);
      controls.appendChild(acts);

      const readings = document.createElement("div");
      readings.className = "sim-readouts";
      this.cfg.readouts && this.cfg.readouts.forEach((r) => {
        const d = document.createElement("div");
        d.className = "readout";
        d.dataset.readout = r;
        d.innerHTML = `<small>${READ_LABEL[r] || r}</small><strong>—</strong>`;
        readings.appendChild(d);
      });
      controls.appendChild(readings);

      if (legendBox) {
        const items = {
          target: ["k-target", "目标值"],
          actual: ["k-actual", "实际值"],
          output: ["k-output", "输出 / PWM"],
          ghost: ["k-ghost", "对照曲线"]
        };
        const list = (this.cfg.legend || []).filter((k) => k !== "terms").map((k) => items[k]).filter(Boolean);
        if ((this.cfg.legend || []).includes("terms")) {
          list.push(["k-p", "P"], ["k-i", "I"], ["k-d", "D"]);
        }
        legendBox.innerHTML = list.map(([cls, text]) => `<span class="${cls}"><i></i>${text}</span>`).join("");
      }
    }

    bindActions() {
      $$("[data-action]", this.card).forEach((b) => {
        b.addEventListener("click", () => this.action(b.dataset.action, b));
      });
    }

    applyPreset(p, button) {
      $$(".preset-chip", this.card).forEach((b) => b.classList.toggle("active", b === button));
      ["kp", "ki", "kd"].forEach((k) => {
        if (p[k] === undefined) return;
        this.state[k] = p[k];
        const input = $(`[data-param="${k}"]`, this.card);
        const s = (this.cfg.sliders || []).find((x) => x.key === k);
        if (input && s) {
          input.value = p[k];
          $(`[data-val="${k}"]`, this.card).textContent = p[k].toFixed(s.digits ?? 2);
        }
      });
    }

    setVariant(id) {
      this.variant = id;
      this.flags = { ...(VARIANTS[id]?.flags || {}) };
      this.mode = id === "incremental" ? "incremental" : "position";
      $$(".seg button", this.card).forEach((b) => b.classList.toggle("active", b.dataset.variant === id));
      this.resetRun(false);
    }

    action(name, button) {
      switch (name) {
        case "reverse":
          this.baseTarget = -this.baseTarget;
          this.target = this.baseTarget;
          break;
        case "disturb":
          this.plant.dist = -this.cfg.gain * 22;
          this.disturbUntil = this.time + 1.6;
          break;
        case "stall":
          this.plant.stalled = true;
          this.stallUntil = this.time + 1.5;
          break;
        case "noise":
          this.noise = !this.noise;
          button.classList.toggle("active", this.noise);
          button.textContent = this.noise ? "关闭噪声" : "加测量噪声";
          break;
        case "freeze":
          this.ghost = this.history.map((s) => ({ ...s, t: s.t - this.ghostBase }));
          break;
        case "pause":
          this.running = !this.running;
          button.textContent = this.running ? "暂停" : "继续";
          this.updateLive();
          break;
        case "reset":
        default:
          this.resetRun(true);
          break;
      }
    }

    resetRun(full) {
      this.ctrl.reset();
      this.plant.reset();
      this.time = 0;
      this.acc = 0;
      this.nextTick = 0;
      this.history = [];
      this.scriptIndex = 0;
      this.target = this.baseTarget;
      this.stallUntil = 0;
      this.disturbUntil = 0;
      this.ghostBase = 0;
      if (full) { this.ghost = null; this.baseTarget = this.cfg.target; this.target = this.cfg.target; }
      $$('[data-action="noise"]', this.card).forEach((b) => {
        if (this.noise) return;
        b.classList.remove("active");
        b.textContent = "加测量噪声";
      });
    }

    updateLive() {
      if (!this.live) return;
      this.live.classList.toggle("paused", !this.running);
      this.live.innerHTML = `<i></i>${this.running ? "运行中" : "已暂停"}`;
    }

    runScript() {
      const script = this.cfg.script || [];
      while (this.scriptIndex < script.length && this.time >= script[this.scriptIndex].t) {
        const step = script[this.scriptIndex];
        if (step.type === "stall") {
          this.plant.stalled = true;
          this.stallUntil = this.time + step.duration;
        } else if (step.type === "target") {
          this.target = step.value;
        }
        this.scriptIndex += 1;
      }
    }

    tick(dtReal) {
      if (!this.running || !this.seen) return;
      this.acc += dtReal;
      const step = 0.001;
      let guard = 0;
      while (this.acc >= step && guard < 240) {
        this.acc -= step;
        guard += 1;
        this.time += step;

        if (this.stallUntil && this.time > this.stallUntil) { this.plant.stalled = false; this.stallUntil = 0; }
        if (this.disturbUntil && this.time > this.disturbUntil) { this.plant.dist = 0; this.disturbUntil = 0; }

        this.runScript();
        this.plant.step(step);

        if (this.time >= this.nextTick) {
          this.nextTick += 0.04;
          const cfg = {
            kp: this.state.kp, ki: this.state.ki, kd: this.state.kd,
            flags: this.flags, outMin: -this.cfg.outMax, outMax: this.cfg.outMax, mode: this.mode
          };
          const base = this.cfg.plant === "speed" ? this.plant.v : this.plant.x;
          const actual = base + (this.noise ? (Math.random() - 0.5) * 6 : 0);
          const r = this.ctrl.update(cfg, this.target, actual);
          this.plant.u = r.out;
          this.record(r, actual);
        }
      }
    }

    record(r, actual) {
      this.history.push({
        t: this.time, target: this.target, actual,
        out: r.out, p: r.p, i: r.i, d: r.d,
        error: r.error, integral: r.integral,
        delta: r.out - (this.lastOut ?? 0)
      });
      this.lastOut = r.out;
      if (this.history.length > 2600) this.history.splice(0, this.history.length - 2600);
    }

    draw() {
      const view = { tEnd: Math.max(this.time, 0.5), window: this.cfg.window };
      this.chart.drawResponse(this.history, view, this.cfg, this.ghost);
      this.termsChart.drawTerms(this.history, view, this.ghost);
      this.updateReadouts();
    }

    updateReadouts() {
      const h = this.history[this.history.length - 1];
      if (!h) return;
      const set = (key, text, tone) => {
        const el = $(`[data-readout="${key}"] strong`, this.card);
        if (!el) return;
        el.textContent = text;
        const box = el.closest(".readout");
        box.classList.remove("good", "warn");
        if (tone) box.classList.add(tone);
      };
      const target = Math.abs(this.target) || 1;

      let maxSince = -Infinity;
      for (let i = this.history.length - 1; i >= 0; i -= 1) {
        const s = this.history[i];
        if (s.target !== this.target) break;
        if (s.actual > maxSince) maxSince = s.actual;
      }
      const over = maxSince > this.target ? ((maxSince - this.target) / target) * 100 : 0;

      const recent = this.history.filter((s) => s.t > h.t - 1);
      const meanErr = recent.reduce((a, s) => a + s.error, 0) / Math.max(1, recent.length);

      set("error", fmt(h.error, 1), Math.abs(h.error) < target * 0.02 ? "good" : null);
      set("actual", fmt(h.actual, 1));
      set("out", fmt(h.out, 1));
      set("integral", fmt(h.integral, 0), Math.abs(h.integral) > 1500 ? "warn" : null);
      set("delta", `${h.delta >= 0 ? "+" : ""}${fmt(h.delta, 2)}`);
      set("over", `${over > 0.5 ? over.toFixed(1) : "0.0"}%`, over > 12 ? "warn" : null);
      set("stead", fmt(meanErr, 1), Math.abs(meanErr) < target * 0.01 ? "good" : null);
      set("deriv", fmt(h.d, 0));
    }
  }

  const sims = [];
  $$("[data-sim]").forEach((card) => {
    const cfg = SIMS[card.dataset.sim];
    if (!cfg) return;
    const sim = new Sim(card, card.dataset.sim, cfg);
    sims.push(sim);
    if ("IntersectionObserver" in window) {
      const io = new IntersectionObserver((entries) => {
        entries.forEach((e) => { sim.seen = e.isIntersecting; });
      }, { rootMargin: "140px" });
      io.observe(card);
    } else {
      sim.seen = true;
    }
  });

  let last = performance.now();
  function frame(now) {
    const dt = Math.min(0.05, (now - last) / 1000);
    last = now;
    sims.forEach((s) => {
      if (!s.seen) return;
      s.tick(dt);
      s.draw();
    });
    window.requestAnimationFrame(frame);
  }
  if (sims.length) window.requestAnimationFrame(frame);
})();
