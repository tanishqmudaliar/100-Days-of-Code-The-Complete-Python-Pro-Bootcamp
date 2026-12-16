const panel = document.querySelector(".arcade");
const canvas = panel.querySelector("canvas");
const ctx = canvas.getContext("2d");
ctx.scale(2, 2);
const play = document.querySelector("#play");
const restart = document.querySelector("#restart");
const message = document.querySelector("#message");
const score = document.querySelector("#score");
const pick = document.querySelector("#pick");
const inks = ["#ff7669", "#ffa347", "#ffdc58", "#65e89d", "#5dbfff", "#bf95ff"];
const names = ["Red", "Orange", "Yellow", "Green", "Blue", "Purple"];
const keys = new Set();
const touches = new Map();
const random = n => Math.floor(Math.random() * n);
const clamp = (v, low, high) => Math.max(low, Math.min(high, v));

function box(x, y, w, h, ink, radius = 0) {
  ctx.fillStyle = ink;
  if (!radius) return ctx.fillRect(x, y, w, h);
  ctx.beginPath();
  ctx.roundRect(x, y, w, h, radius);
  ctx.fill();
}

function dot(x, y, r, ink) {
  ctx.beginPath();
  ctx.arc(x, y, r, 0, Math.PI * 2);
  ctx.fillStyle = ink;
  ctx.fill();
}

function label(text, x, y, size, ink = "#fff") {
  ctx.fillStyle = ink;
  ctx.textAlign = "center";
  ctx.textBaseline = "middle";
  ctx.font = "bold " + size + "px system-ui";
  ctx.fillText(text, x, y);
}

function turtle(x, y, color, angle, stride) {
  ctx.save();
  ctx.translate(x, y);
  ctx.rotate(angle);
  for (const side of [-1, 1]) {
    for (const leg of [-1, 1]) dot(leg * 11 + leg * side * stride, side * 12, 5, "#bff8c7");
  }
  dot(18, 0, 8, "#bff8c7");
  for (const side of [-1, 1]) dot(21, side * 3, 1.7, "#082925");
  dot(0, 0, 17, "#082925");
  dot(0, 0, 15, color);
  dot(0, 0, 10, "#10252255");
  dot(-3, -4, 4, "#ffffff77");
  ctx.restore();
}

function race() {
  names.forEach(name => pick.add(new Option(name, name)));
  let positions, elapsed;
  return {
    reset() {
      elapsed = 0;
      positions = names.map(() => 68);
      score.textContent = "6 racers";
    },
    update(dt) {
      elapsed += dt;
      if (elapsed < .06) return;
      elapsed -= .06;
      const winners = [];
      positions.forEach((x, i) => {
        positions[i] = x + 1 + random(10);
        if (positions[i] >= 644) winners.push(i);
      });
      if (winners.length) {
        const winner = names[winners[random(winners.length)]];
        score.textContent = winner + " wins";
        finish(winner === pick.value ? "You picked the winner!" : "Your pick was " + pick.value + ".");
      }
    },
    draw() {
      positions.forEach((x, i) => {
        box(0, i * 80, 720, 80, i % 2 ? "#1a504b" : "#164641");
        box(0, i * 80, 8, 80, inks[i]);
        label(i + 1, 27, i * 80 + 40, 20, inks[i]);
        for (let j = 105; j < 650; j += 48) box(j, i * 80 + 39, 16, 2, "#ffffff33");
        if (i === pick.selectedIndex) dot(x, i * 80 + 40, 24, "#ffffff66");
        turtle(x, i * 80 + 40, inks[i], 0, Math.sin(x / 8) * 3);
      });
      for (let j = 0; j < 40; j++) box(670 + j % 2 * 12, j * 12, 12, 12, "#fff");
    }
  };
}

function snake() {
  let body, food, direction, next, elapsed, best = 0;
  const storageKey = "orchard-best";
  try { best = Number(localStorage.getItem(storageKey)) || 0; } catch {}
  const vectors = {w:[0,-1], s:[0,1], a:[-1,0], d:[1,0]};
  function placeApple() {
    const occupied = new Set(body.map(([x, y]) => y * 30 + x));
    const free = [];
    for (let n = 0; n < 600; n++) if (!occupied.has(n)) free.push(n);
    const cell = free[random(free.length)];
    food = free.length ? [cell % 30, Math.floor(cell / 30)] : null;
    const points = body.length - 3;
    if (points > best) {
      best = points;
      try { localStorage.setItem(storageKey, best); } catch {}
    }
    score.textContent = "Apples " + points + "  ·  Best " + best;
    if (!food) finish("Orchard cleared!");
  }
  return {
    reset() {
      elapsed = 0;
      body = [[14,10], [13,10], [12,10]];
      direction = next = vectors.d;
      placeApple();
    },
    key(key) {
      const vector = vectors[key];
      if (vector && (vector[0] !== -direction[0] || vector[1] !== -direction[1])) next = vector;
    },
    swipe(dx, dy) {
      if (Math.max(Math.abs(dx), Math.abs(dy)) < 10) return;
      this.key(Math.abs(dx) > Math.abs(dy) ? (dx > 0 ? "d" : "a") : (dy > 0 ? "s" : "w"));
    },
    update(dt) {
      elapsed += dt;
      const delay = Math.max(.07, .2 - .025 * Math.floor((body.length - 3) / 10));
      if (elapsed < delay) return;
      elapsed -= delay;
      direction = next;
      const x = body[0][0] + direction[0], y = body[0][1] + direction[1];
      const eating = x === food[0] && y === food[1];
      if (x < 0 || y < 0 || x >= 30 || y >= 20) return finish("You reached the edge.");
      const occupied = eating ? body : body.slice(0, -1);
      if (occupied.some(([a,b]) => a === x && b === y)) return finish("You hit your tail.");
      if (!eating) body.pop();
      body.unshift([x, y]);
      if (eating) placeApple();
    },
    draw() {
      box(0, 0, 720, 480, "#103831");
      for (let i = 0; i < 600; i++) {
        if ((i + Math.floor(i / 30)) % 2) box(i % 30 * 24, Math.floor(i / 30) * 24, 24, 24, "#153f38");
      }
      if (food) {
        const x = food[0] * 24 + 12, y = food[1] * 24 + 12;
        dot(x, y + 2, 10, inks[0]);
        dot(x - 3, y, 2, "#fff");
        box(x, y - 11, 8, 4, inks[3], 2);
      }
      body.forEach(([x,y], i) => box(x*24+1, y*24+1, 22, 22, i ? inks[3] : inks[2], 7));
      const [dx, dy] = direction;
      for (const sign of [-1, 1]) {
        dot(body[0][0]*24 + 12 + 5*(dx + sign*dy), body[0][1]*24 + 12 + 5*(dy + sign*dx), 2.5, "#103831");
      }
    }
  };
}

function rally() {
  let paddles, points, x, y, vx, vy, serveDelay;
  function serve(side) {
    x = 360;
    y = 240;
    vx = side * 280;
    vy = (Math.random() < .5 ? -1 : 1) * (85 + random(120));
    serveDelay = .7;
    score.textContent = "Left " + points[0] + "  :  " + points[1] + " Right";
  }
  return {
    reset() {
      paddles = [240, 240];
      points = [0, 0];
      serve(random(2) ? 1 : -1);
    },
    drag(side, y) { paddles[side] = clamp(y, 50, 430); },
    update(dt) {
      for (const [i, up, down] of [[0, "w", "s"], [1, "arrowup", "arrowdown"]]) {
        this.drag(i, paddles[i] + (keys.has(down) - keys.has(up)) * 410 * dt);
      }
      if (serveDelay > 0) { serveDelay -= dt; return; }
      x += vx * dt;
      y += vy * dt;
      if (y <= 10 || y >= 470) {
        y = clamp(y, 10, 470);
        vy = -vy;
      }
      const side = vx < 0 ? 0 : 1;
      const offset = y - paddles[side];
      if ((side ? x >= 676 && x <= 696 : x <= 44 && x >= 24) && Math.abs(offset) <= 59) {
        x = side ? 676 : 44;
        vx = -Math.sign(vx) * Math.min(650, Math.abs(vx) * 1.1);
        vy = offset * 6;
      }
      if (x < -10 || x > 730) {
        const winner = x < 0 ? 1 : 0;
        points[winner]++;
        serve(winner ? -1 : 1);
        if (points[winner] === 7) finish((winner ? "Right" : "Left") + " player wins!");
      }
    },
    draw() {
      box(0, 0, 720, 480, "#142c44");
      for (let j = 0; j < 480; j += 28) box(358, j, 4, 14, "#ffffff55");
      dot(360, 240, 80, "#ffffff0a");
      paddles.forEach((paddle, i) => {
        const ink = i ? inks[1] : inks[4];
        label(points[i], i ? 442 : 278, 64, 62, ink);
        box(i ? 686 : 18, paddle - 50, 16, 100, ink, 8);
      });
      dot(x, y, 15, "#ffffff22");
      dot(x, y, 10, "#fff");
    }
  };
}

function crossing() {
  let lane, level, cars;
  function addCar(row, x) {
    cars.push({row, x, ink: inks[random(inks.length)]});
  }
  function checkCollision() {
    if (cars.some(car => car.row === lane && Math.abs(car.x - 360) < 53)) {
      finish("Traffic caught you on level " + level + ".");
    }
  }
  function showLevel() {
    score.textContent = "Level " + level;
  }
  return {
    reset() {
      lane = 0;
      level = 1;
      cars = [];
      for (let i = 1; i <= 8; i++) addCar(i, random(680) + 20);
      showLevel();
    },
    key(key) {
      if (key !== "w") return;
      lane++;
      if (lane === 9) {
        lane = 0;
        level++;
        showLevel();
        message.textContent = "Across safely! Traffic speeds up.";
      }
      checkCollision();
    },
    update(dt) {
      const speed = Math.min(340, 85 + (level - 1) * 25);
      for (const car of cars) car.x -= dt * speed;
      cars = cars.filter(car => car.x > -42);
      for (let row = 1; row <= 8; row++) {
        const gap = 760 - Math.max(0, ...cars.filter(c => c.row === row).map(c => c.x));
        if (gap > 225 && (gap > 520 || Math.random() < dt * 1.1)) addCar(row, 760);
      }
      checkCollision();
    },
    draw() {
      box(0, 0, 720, 480, "#215743");
      box(0, 48, 720, 384, "#314354");
      for (let row = 2; row <= 8; row++) {
        for (let x = 0; x < 720; x += 52) box(x, row * 48 - 1, 26, 2, "#ffffff66");
      }
      for (let x = 0; x < 720; x += 32) box(x, 40, 16, 8, inks[2]);
      label("FINISH", 360, 20, 20);
      for (const car of cars) {
        const y = 456 - car.row * 48;
        box(car.x - 36, y - 16, 72, 32, car.ink, 9);
        box(car.x - 17, y - 13, 38, 26, "#173449", 6);
        box(car.x - 7, y - 13, 20, 26, car.ink, 3);
        for (const sign of [-1,1]) dot(car.x - 32, y + sign * 9, 3, "#fffbe3");
      }
      turtle(360, 456 - lane * 48, inks[3], -Math.PI / 2, lane % 2 * 3);
    }
  };
}

const mode = panel.dataset.game;
const game = {race, snake, rally, crossing}[mode]();
let state, frame, last;

function changeState(value, text) {
  state = value;
  message.textContent = text;
  play.textContent = {ready:"Start", running:"Pause", paused:"Resume", done:"Play again"}[state];
  restart.disabled = state === "ready";
  if (pick) pick.disabled = state === "running" || state === "paused";
  keys.clear();
  touches.clear();
  cancelAnimationFrame(frame);
}

function finish(text) { changeState("done", text); }

function reset() {
  changeState("ready", "Ready to play");
  game.reset();
  game.draw();
}

function animate(now) {
  const dt = Math.min(.025, (now - last) / 1000);
  last = now;
  game.update(dt);
  game.draw();
  if (state === "running") frame = requestAnimationFrame(animate);
}

function toggle() {
  if (state === "running") return changeState("paused", "Paused");
  if (state === "done") reset();
  changeState("running", "Playing");
  last = performance.now();
  frame = requestAnimationFrame(animate);
}

play.onclick = toggle;
restart.onclick = () => { reset(); toggle(); };
if (pick) pick.onchange = () => state === "done" ? reset() : game.draw();
window.addEventListener("blur", () => { if (state === "running") toggle(); });

const arrows = {arrowup:"w", arrowdown:"s", arrowleft:"a", arrowright:"d"};
window.addEventListener("keydown", event => {
  const key = event.key.toLowerCase();
  if (event.altKey || event.ctrlKey || event.metaKey || event.target.tagName === "SELECT") return;
  if (key === " " && event.target.tagName !== "BUTTON") {
    event.preventDefault();
    if (!event.repeat) toggle();
    return;
  }
  if (state !== "running" || !(key in arrows || ["w","a","s","d"].includes(key))) return;
  event.preventDefault();
  keys.add(key);
  if (!event.repeat) {
    game.key?.(arrows[key] || key);
    game.draw();
  }
});
window.addEventListener("keyup", event => keys.delete(event.key.toLowerCase()));

canvas.addEventListener("pointerdown", event => {
  if (state !== "running") return;
  const bounds = canvas.getBoundingClientRect();
  const side = event.clientX - bounds.left < bounds.width / 2 ? 0 : 1;
  canvas.setPointerCapture(event.pointerId);
  touches.set(event.pointerId, {x:event.clientX, y:event.clientY, side});
  game.drag?.(side, (event.clientY - bounds.top) * 480 / bounds.height);
  if (mode === "crossing") game.key("w");
  game.draw();
});
canvas.addEventListener("pointermove", event => {
  const start = touches.get(event.pointerId);
  if (!start) return;
  const bounds = canvas.getBoundingClientRect();
  game.drag?.(start.side, (event.clientY - bounds.top) * 480 / bounds.height);
});
canvas.addEventListener("pointerup", event => {
  const start = touches.get(event.pointerId);
  if (start) game.swipe?.(event.clientX - start.x, event.clientY - start.y);
  touches.delete(event.pointerId);
});
canvas.addEventListener("pointercancel", event => touches.delete(event.pointerId));
reset();
