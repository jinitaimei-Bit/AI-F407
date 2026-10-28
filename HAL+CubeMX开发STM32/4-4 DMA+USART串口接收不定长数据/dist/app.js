const stages = [
  {
    title: "START：主机发起通信",
    text: "SCL 保持高电平时，SDA 从高变低。所有从机开始监听地址。"
  },
  {
    title: "器件地址 + W：选中 AT24C02",
    text: "主机发送 0xA0。高 7 位是 0x50，最低位 W=0，表示接下来由主机写数据。"
  },
  {
    title: "ACK：从机确认地址匹配",
    text: "第 9 个时钟期间，AT24C02 拉低 SDA。主机收到 ACK，说明寻址成功。"
  },
  {
    title: "寄存器地址：定位 0x00 单元",
    text: "主机发送 0x00，告诉 EEPROM 接下来要访问哪个存储单元。它不是写入的数据。"
  },
  {
    title: "ACK：从机确认收到单元地址",
    text: "AT24C02 再次拉低 SDA。若此处 NACK，应检查器件时序与地址长度配置。"
  },
  {
    title: "DATA：写入数据 0x5A",
    text: "主机按 MSB 优先发送 0101 1010。SCL 高电平期间，SDA 必须保持稳定。"
  },
  {
    title: "ACK：从机确认收到数据",
    text: "从机在第 9 个时钟拉低 SDA。此后主机可以停止，也可以继续发送后续字节。"
  },
  {
    title: "STOP：主机结束本帧",
    text: "SCL 为高时，SDA 从低变高。STOP 后 AT24C02 进入内部写周期，所以要等待再读。"
  }
];

const slots = [{ type: "start", label: "S", stage: 0 }];

function appendByte(value, stage, labels) {
  for (let bit = 7; bit >= 0; bit -= 1) {
    slots.push({
      type: "data",
      value: (value >> bit) & 1,
      label: labels[7 - bit],
      stage
    });
  }
}

appendByte(0xA0, 1, ["A6", "A5", "A4", "A3", "A2", "A1", "A0", "W"]);
slots.push({ type: "data", value: 0, label: "ACK", stage: 2 });
appendByte(0x00, 3, ["R7", "R6", "R5", "R4", "R3", "R2", "R1", "R0"]);
slots.push({ type: "data", value: 0, label: "ACK", stage: 4 });
appendByte(0x5A, 5, ["D7", "D6", "D5", "D4", "D3", "D2", "D1", "D0"]);
slots.push({ type: "data", value: 0, label: "ACK", stage: 6 });
slots.push({ type: "stop", label: "P", stage: 7 });

const svg = document.querySelector("#waveform");
const scope = document.querySelector(".scope-wrap");
const stepCount = document.querySelector("#stepCount");
const stepTitle = document.querySelector("#stepTitle");
const stepText = document.querySelector("#stepText");
const prevButton = document.querySelector("#prevStep");
const nextButton = document.querySelector("#nextStep");
const playButton = document.querySelector("#playFrame");
const reducedMotion = window.matchMedia("(prefers-reduced-motion: reduce)");
let currentStage = 0;
let playTimer = null;

function drawWaveform() {
  const startX = 42;
  const slotWidth = 24;
  const sclHigh = 58;
  const sclLow = 88;
  const sdaHigh = 138;
  const sdaLow = 168;
  let sclPath = `M ${startX} ${sclHigh}`;
  let sdaPath = `M ${startX} ${sdaHigh}`;
  let previousScl = sclHigh;
  let previousSda = sdaHigh;
  let grid = "";
  let labels = "";

  slots.forEach((slot, index) => {
    const x = startX + index * slotWidth;
    grid += `<path d="M ${x} 44 V 183" />`;
    labels += `<text class="wave-bit" x="${x + slotWidth / 2}" y="31">${slot.label}</text>`;

    if (slot.type === "start") {
      sclPath += ` L ${x + slotWidth} ${sclHigh}`;
      sdaPath += ` L ${x + slotWidth / 2} ${sdaHigh} L ${x + slotWidth / 2} ${sdaLow} L ${x + slotWidth} ${sdaLow}`;
      previousScl = sclHigh;
      previousSda = sdaLow;
      return;
    }

    if (slot.type === "stop") {
      sclPath += ` L ${x} ${sclHigh} L ${x + slotWidth} ${sclHigh}`;
      sdaPath += ` L ${x + slotWidth / 2} ${sdaLow} L ${x + slotWidth / 2} ${sdaHigh} L ${x + slotWidth} ${sdaHigh}`;
      previousScl = sclHigh;
      previousSda = sdaHigh;
      return;
    }

    const nextSda = slot.value ? sdaHigh : sdaLow;
    sclPath += ` L ${x} ${previousScl} L ${x} ${sclLow}`;
    sclPath += ` L ${x + slotWidth * 0.2} ${sclLow} L ${x + slotWidth * 0.2} ${sclHigh}`;
    sclPath += ` L ${x + slotWidth * 0.8} ${sclHigh} L ${x + slotWidth * 0.8} ${sclLow} L ${x + slotWidth} ${sclLow}`;
    sdaPath += ` L ${x} ${previousSda} L ${x} ${nextSda} L ${x + slotWidth} ${nextSda}`;
    previousScl = sclLow;
    previousSda = nextSda;
  });

  svg.innerHTML = `
    <title id="waveTitle">AT24C02 单字节写入时序</title>
    <desc id="waveDesc">起始条件后发送器件地址与写位、寄存器地址 0x00、数据 0x5A，最后发送停止条件。</desc>
    <rect id="stageHighlight" class="wave-highlight" x="44" y="42" width="20" height="143" rx="3" />
    <g class="wave-grid">${grid}</g>
    <text class="wave-label" x="4" y="78">SCL</text>
    <text class="wave-label" x="4" y="158">SDA</text>
    ${labels}
    <path class="wave-scl" d="${sclPath}" />
    <path class="wave-sda" d="${sdaPath}" />
  `;
}

function stopPlayback() {
  window.clearInterval(playTimer);
  playTimer = null;
  playButton.innerHTML = '<span aria-hidden="true">▶</span> 播放一帧';
}

function updateStage({ scroll = true } = {}) {
  const stage = stages[currentStage];
  const stageSlots = slots
    .map((slot, index) => ({ ...slot, index }))
    .filter((slot) => slot.stage === currentStage);
  const first = stageSlots[0].index;
  const last = stageSlots[stageSlots.length - 1].index;
  const highlight = document.querySelector("#stageHighlight");
  const x = 42 + first * 24 + 2;
  const width = (last - first + 1) * 24 - 4;

  highlight.setAttribute("x", x);
  highlight.setAttribute("width", width);
  stepCount.textContent = `${String(currentStage + 1).padStart(2, "0")} / 08`;
  stepTitle.textContent = stage.title;
  stepText.textContent = stage.text;
  prevButton.disabled = currentStage === 0;
  nextButton.disabled = currentStage === stages.length - 1;

  if (scroll) {
    const scale = svg.getBoundingClientRect().width / 760;
    const target = x * scale;
    const rightEdge = (x + width) * scale;
    if (target < scope.scrollLeft || rightEdge > scope.scrollLeft + scope.clientWidth) {
      scope.scrollTo({
        left: Math.max(0, target - scope.clientWidth * 0.2),
        behavior: reducedMotion.matches ? "auto" : "smooth"
      });
    }
  }
}

function startPlayback() {
  if (currentStage === stages.length - 1) {
    currentStage = 0;
    updateStage();
  }
  playButton.innerHTML = '<span aria-hidden="true">Ⅱ</span> 暂停播放';
  playTimer = window.setInterval(() => {
    if (currentStage === stages.length - 1) {
      stopPlayback();
      return;
    }
    currentStage += 1;
    updateStage();
  }, 1150);
}

prevButton.addEventListener("click", () => {
  stopPlayback();
  currentStage = Math.max(0, currentStage - 1);
  updateStage();
});

nextButton.addEventListener("click", () => {
  stopPlayback();
  currentStage = Math.min(stages.length - 1, currentStage + 1);
  updateStage();
});

playButton.addEventListener("click", () => {
  if (playTimer) {
    stopPlayback();
  } else {
    startPlayback();
  }
});

document.querySelector("#analyzer").addEventListener("keydown", (event) => {
  if (event.key === "ArrowLeft") {
    event.preventDefault();
    prevButton.click();
  }
  if (event.key === "ArrowRight") {
    event.preventDefault();
    nextButton.click();
  }
});

drawWaveform();
updateStage({ scroll: false });

const addressRange = document.querySelector("#addressRange");
const addressValue = document.querySelector("#addressValue");
const writeAddress = document.querySelector("#writeAddress");
const readAddress = document.querySelector("#readAddress");
const halAddress = document.querySelector("#halAddress");

function toHex(value) {
  return `0x${value.toString(16).toUpperCase().padStart(2, "0")}`;
}

addressRange.addEventListener("input", () => {
  const address = Number(addressRange.value);
  addressValue.textContent = toHex(address);
  writeAddress.textContent = toHex(address << 1);
  readAddress.textContent = toHex((address << 1) | 1);
  halAddress.textContent = toHex(address << 1);
});

function legacyCopy(text) {
  const textarea = document.createElement("textarea");
  textarea.value = text;
  textarea.style.position = "fixed";
  textarea.style.opacity = "0";
  document.body.appendChild(textarea);
  textarea.select();
  const copied = document.execCommand("copy");
  textarea.remove();
  if (!copied) throw new Error("Copy command was rejected");
}

async function copyText(text) {
  if (navigator.clipboard && window.isSecureContext) {
    try {
      await navigator.clipboard.writeText(text);
      return;
    } catch {
      legacyCopy(text);
      return;
    }
  }
  legacyCopy(text);
}

document.querySelectorAll(".copy-button").forEach((button) => {
  button.addEventListener("click", async () => {
    const code = button.closest(".code-window").querySelector("pre code").textContent;
    const original = button.textContent;
    try {
      await copyText(code);
      button.textContent = "已复制";
    } catch {
      const range = document.createRange();
      range.selectNodeContents(button.closest(".code-window").querySelector("pre code"));
      const selection = window.getSelection();
      selection.removeAllRanges();
      selection.addRange(range);
      button.textContent = "已选中，请复制";
    }
    window.setTimeout(() => {
      button.textContent = original;
    }, 1600);
  });
});

const progress = document.querySelector("#readingProgress");
function updateProgress() {
  const available = document.documentElement.scrollHeight - window.innerHeight;
  const ratio = available > 0 ? window.scrollY / available : 0;
  progress.style.width = `${Math.min(100, Math.max(0, ratio * 100))}%`;
}

window.addEventListener("scroll", updateProgress, { passive: true });
window.addEventListener("resize", updateProgress);
updateProgress();

const observedSections = ["protocol", "case", "practice"]
  .map((id) => document.getElementById(id));

const sectionObserver = new IntersectionObserver((entries) => {
  entries.forEach((entry) => {
    if (!entry.isIntersecting) return;
    document.querySelectorAll(".desktop-nav a, .mobile-dock a").forEach((link) => {
      const active = link.getAttribute("href") === `#${entry.target.id}`;
      if (active) {
        link.setAttribute("aria-current", "true");
      } else {
        link.removeAttribute("aria-current");
      }
    });
  });
}, { rootMargin: "-18% 0px -65% 0px" });

observedSections.forEach((section) => sectionObserver.observe(section));
