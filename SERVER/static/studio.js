const canvas = document.querySelector("canvas");
const ctx = canvas.getContext("2d");
const palette = JSON.parse(canvas.dataset.palette);
const sketch = document.querySelector("#sketch");
const colors = document.querySelector("#colors");
const steps = document.querySelector("#steps");
const play = document.querySelector("#play");
const download = document.querySelector("#download");
const descriptions = {
  spirograph: "Draw 180 circles, turning two degrees after each circle.",
  dashes: "Move ten units with the pen down, then skip ten with the pen up.",
  square: "Turn left 90 degrees after each of four equal sides.",
  shapes: "Draw a triangle through a decagon. Turn 360° divided by the number of sides.",
  walk: "Take 300 steps, choosing a random compass direction each time.",
  dots: "Paint ten rows of ten dots, cycling through 30 colors sampled from the project image."
};
for (const color of palette) {
  const chip = document.createElement("span");
  chip.style.background = color;
  chip.title = color;
  document.querySelector("#palette").append(chip);
}

let drawing, timer;
function buildDrawing() {
  const marks = [];
  const color = i => colors.value === "image" ? palette[i % palette.length]
    : `hsl(${Math.random() * 360} 68% 38%)`;
  function line(x, y, x2, y2, ink, width = 2) {
    marks.push(() => {
      ctx.beginPath();
      ctx.moveTo(x, y);
      ctx.lineTo(x2, y2);
      ctx.strokeStyle = ink;
      ctx.lineWidth = width;
      ctx.stroke();
    });
  }
  function circle(x, y, radius, ink, fill) {
    marks.push(() => {
      ctx.beginPath();
      ctx.arc(x, y, radius, 0, Math.PI * 2);
      ctx.strokeStyle = ctx.fillStyle = ink;
      ctx.lineWidth = 1;
      if (fill) ctx.fill();
      else ctx.stroke();
    });
  }
  function polygon(n, x, y, length, turn, ink) {
    for (let i = 0; i < n; i++) {
      const nextX = x + length * Math.cos(turn * i);
      const nextY = y + length * Math.sin(turn * i);
      line(x, y, nextX, nextY, ink);
      x = nextX;
      y = nextY;
    }
  }
  switch (sketch.value) {
    case "spirograph":
      for (let i = 0; i < 180; i++) {
        const angle = i * Math.PI / 90;
        circle(250 + 100 * Math.sin(angle), 250 - 100 * Math.cos(angle), 100, color(i));
      }
      break;
    case "square":
      polygon(4, 100, 400, 300, -Math.PI / 2, color(0));
      break;
    case "shapes":
      for (let n = 3; n <= 10; n++) polygon(n, 190, 60, 120, 2 * Math.PI / n, color(n));
      break;
    case "dashes":
      for (let x = 50; x < 450; x += 40) line(x, 250, x + 20, 250, color(marks.length), 4);
      break;
    case "dots":
      for (let i = 0; i < 100; i++) circle(25 + i % 10 * 50, 475 - Math.floor(i / 10) * 50, 20, color(i), true);
      break;
    case "walk": {
      const xs = [0], ys = [0];
      for (let i = 0; i < 300; i++) {
        const direction = Math.floor(Math.random() * 4);
        xs.push(xs[i] + [1, 0, -1, 0][direction]);
        ys.push(ys[i] + [0, 1, 0, -1][direction]);
      }
      const span = values => Math.max(...values) - Math.min(...values);
      const scale = 460 / Math.max(span(xs), span(ys));
      const fit = values => values.map(v => 250 + (v - Math.min(...values) - span(values) / 2) * scale);
      const x = fit(xs), y = fit(ys);
      for (let i = 0; i < 300; i++) line(x[i], y[i], x[i+1], y[i+1], color(i), scale / 2);
      break;
    }
  }
  return marks;
}

function pause() {
  clearInterval(timer);
  timer = null;
  play.textContent = "Play";
}
function render(count) {
  ctx.fillStyle = "white";
  ctx.fillRect(0, 0, 500, 500);
  for (let i = 0; i < count; i++) drawing[i]();
  steps.value = count;
  document.querySelector("output").textContent = count + " / " + drawing.length;
  if (count === drawing.length) {
    pause();
    play.textContent = "Replay";
  }
}
function start() {
  if (+steps.value === drawing.length) render(0);
  play.textContent = "Pause";
  timer = setInterval(() => render(+steps.value + 1), Math.max(16, 3200 / drawing.length));
}
function redraw() {
  pause();
  document.querySelector("#description").textContent = descriptions[sketch.value];
  document.querySelector("#palette").hidden = colors.value !== "image";
  drawing = buildDrawing();
  steps.max = drawing.length;
  render(drawing.length);
}
ctx.scale(2, 2);
ctx.lineCap = "round";
steps.oninput = () => { pause(); render(+steps.value); };
play.onclick = () => timer ? pause() : start();
colors.onchange = document.querySelector("#reset").onclick = redraw;
sketch.onchange = () => {
  colors.value = sketch.value === "dots" ? "image" : "random";
  redraw();
};
download.href = "#";
download.onclick = () => {
  download.download = sketch.value + ".png";
  download.href = canvas.toDataURL();
};
redraw();
