(() => {
  "use strict";

  const $ = (selector, root = document) => root.querySelector(selector);
  const $$ = (selector, root = document) => [...root.querySelectorAll(selector)];

  const clockInput = $("#timer-clock");
  const pscInput = $("#timer-psc");
  const arrInput = $("#timer-arr");
  const ccrInput = $("#timer-ccr");
  const calcError = $("#calc-error");
  const calcStatus = $("#calc-status");
  const presets = $$(".preset");

  function trimNumber(value, digits = 3) {
    return Number(value.toFixed(digits)).toLocaleString("zh-CN", { maximumFractionDigits: digits });
  }

  function formatFrequency(hz) {
    if (hz >= 1e6) return `${trimNumber(hz / 1e6)} MHz`;
    if (hz >= 1e3) return `${trimNumber(hz / 1e3)} kHz`;
    return `${trimNumber(hz)} Hz`;
  }

  function formatPeriod(seconds) {
    if (seconds >= 1) return `${trimNumber(seconds)} s`;
    if (seconds >= 1e-3) return `${trimNumber(seconds * 1e3)} ms`;
    return `${trimNumber(seconds * 1e6)} μs`;
  }

  function drawPwm(duty) {
    const left = 20;
    const right = 780;
    const high = 30;
    const low = 145;
    const width = (right - left) / 2;
    let path = `M${left} ${low}`;

    for (let period = 0; period < 2; period += 1) {
      const x = left + period * width;
      if (duty <= 0) {
        path += `L${x} ${low}L${x + width} ${low}`;
      } else if (duty >= 1) {
        path += `L${x} ${high}L${x + width} ${high}`;
      } else {
        const fallingEdge = x + width * duty;
        path += `L${x} ${low}L${x} ${high}L${fallingEdge} ${high}L${fallingEdge} ${low}L${x + width} ${low}`;
      }
    }
    $("#pwm-wave").setAttribute("d", path);
  }

  function markMatchingPreset() {
    const values = [clockInput, pscInput, arrInput, ccrInput].map((input) => Number(input.value));
    presets.forEach((button) => {
      const presetValues = [button.dataset.clock, button.dataset.psc, button.dataset.arr, button.dataset.ccr].map(Number);
      const matches = values.every((value, index) => value === presetValues[index]);
      button.classList.toggle("active", matches);
    });
  }

  function calculate() {
    const clockMHz = Number(clockInput.value);
    const psc = Number(pscInput.value);
    const arr = Number(arrInput.value);
    const ccr = Number(ccrInput.value);
    const registerValues = [
      { name: "PSC", value: psc },
      { name: "ARR", value: arr },
      { name: "CCR", value: ccr }
    ];
    const invalidRegister = registerValues.find(({ value }) => !Number.isInteger(value) || value < 0 || value > 65535);

    if (!Number.isFinite(clockMHz) || clockMHz <= 0 || clockMHz > 500) {
      calcError.textContent = "TIM_CLK 必须在 0–500 MHz 之间，且不能为 0。";
    } else if (invalidRegister) {
      calcError.textContent = `${invalidRegister.name} 必须是 0–65535 之间的整数。`;
    } else {
      calcError.textContent = "";
    }

    if (calcError.textContent) {
      calcStatus.textContent = "请检查输入";
      ["#update-frequency", "#update-period", "#counter-frequency", "#duty-value"].forEach((id) => { $(id).textContent = "—"; });
      $("#wave-duty-label").textContent = "等待有效参数";
      return;
    }

    const counterHz = clockMHz * 1e6 / (psc + 1);
    const updateHz = counterHz / (arr + 1);
    const periodSeconds = 1 / updateHz;
    const duty = Math.min(1, ccr / (arr + 1));

    calcStatus.textContent = "参数有效";
    $("#counter-frequency").textContent = formatFrequency(counterHz);
    $("#update-frequency").textContent = formatFrequency(updateHz);
    $("#update-period").textContent = formatPeriod(periodSeconds);
    $("#duty-value").textContent = `${trimNumber(duty * 100, 2)}%`;
    $("#wave-duty-label").textContent = `CCR = ${ccr} · ${trimNumber(duty * 100, 2)}% · ${arr + 1} counts`;
    $("#pwm-scope").setAttribute("aria-label", `PWM 频率 ${formatFrequency(updateHz)}，占空比 ${trimNumber(duty * 100, 2)}%`);
    drawPwm(duty);
    markMatchingPreset();
  }

  [clockInput, pscInput, arrInput, ccrInput].forEach((input) => input.addEventListener("input", calculate));
  presets.forEach((button) => {
    button.addEventListener("click", () => {
      clockInput.value = button.dataset.clock;
      pscInput.value = button.dataset.psc;
      arrInput.value = button.dataset.arr;
      ccrInput.value = button.dataset.ccr;
      calculate();
    });
  });
  calculate();

  function activateTab(button, moveFocus = false) {
    const group = button.closest("[data-tab-group]");
    const tabs = $$(".tab", group);
    tabs.forEach((tab) => {
      const selected = tab === button;
      tab.classList.toggle("active", selected);
      tab.setAttribute("aria-selected", String(selected));
      tab.tabIndex = selected ? 0 : -1;
      const panel = document.getElementById(tab.dataset.tabTarget);
      panel.classList.toggle("active", selected);
      panel.hidden = !selected;
    });
    if (moveFocus) button.focus();
  }

  $$(".tab").forEach((button) => {
    button.addEventListener("click", () => activateTab(button));
    button.addEventListener("keydown", (event) => {
      const tabs = $$(".tab", button.closest("[data-tab-group]"));
      const index = tabs.indexOf(button);
      let nextIndex = null;
      if (event.key === "ArrowRight") nextIndex = (index + 1) % tabs.length;
      if (event.key === "ArrowLeft") nextIndex = (index - 1 + tabs.length) % tabs.length;
      if (event.key === "Home") nextIndex = 0;
      if (event.key === "End") nextIndex = tabs.length - 1;
      if (nextIndex !== null) {
        event.preventDefault();
        activateTab(tabs[nextIndex], true);
      }
    });
  });

  async function copyText(text) {
    try {
      if (navigator.clipboard && window.isSecureContext) {
        await navigator.clipboard.writeText(text);
        return;
      }
    } catch {
      /* Fall through to the legacy copy path. */
    }
    const textarea = document.createElement("textarea");
    textarea.value = text;
    textarea.style.position = "fixed";
    textarea.style.top = "0";
    textarea.style.left = "0";
    textarea.style.opacity = "0";
    document.body.appendChild(textarea);
    textarea.focus();
    textarea.select();
    const copied = document.execCommand("copy");
    textarea.remove();
    if (!copied) throw new Error("Copy command failed");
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
        const selection = window.getSelection();
        selection.removeAllRanges();
        selection.addRange(range);
        button.textContent = "已选中";
      }
      window.setTimeout(() => { button.textContent = original; }, 1600);
    });
  });

  const menuButton = $("#menu-button");
  const sidebar = $("#sidebar");
  const scrim = $("#sidebar-scrim");

  function setMenu(open) {
    sidebar.classList.toggle("open", open);
    scrim.classList.toggle("visible", open);
    menuButton.setAttribute("aria-expanded", String(open));
    menuButton.setAttribute("aria-label", open ? "关闭章节目录" : "打开章节目录");
  }

  menuButton.addEventListener("click", () => setMenu(menuButton.getAttribute("aria-expanded") !== "true"));
  scrim.addEventListener("click", () => setMenu(false));
  $$(".nav-link").forEach((link) => link.addEventListener("click", () => setMenu(false)));
  document.addEventListener("keydown", (event) => {
    if (event.key === "Escape") setMenu(false);
  });
  window.addEventListener("resize", () => {
    if (window.innerWidth > 940) setMenu(false);
  });

  const navLinks = $$(".nav-link");
  const sections = navLinks.map((link) => document.querySelector(link.getAttribute("href"))).filter(Boolean);
  let scrollTicking = false;

  function updateScrollState() {
    const scrollTop = window.scrollY;
    const maxScroll = document.documentElement.scrollHeight - window.innerHeight;
    const progress = maxScroll > 0 ? Math.min(100, scrollTop / maxScroll * 100) : 0;
    $("#reading-progress-bar").style.width = `${progress}%`;

    let current = sections[0];
    sections.forEach((section) => {
      if (section.getBoundingClientRect().top <= 170) current = section;
    });
    if (maxScroll - scrollTop < 20) current = sections[sections.length - 1];
    navLinks.forEach((link) => {
      const active = link.getAttribute("href") === `#${current.id}`;
      link.classList.toggle("active", active);
      if (active) link.setAttribute("aria-current", "location");
      else link.removeAttribute("aria-current");
    });
    scrollTicking = false;
  }

  window.addEventListener("scroll", () => {
    if (!scrollTicking) {
      window.requestAnimationFrame(updateScrollState);
      scrollTicking = true;
    }
  }, { passive: true });
  updateScrollState();
})();
