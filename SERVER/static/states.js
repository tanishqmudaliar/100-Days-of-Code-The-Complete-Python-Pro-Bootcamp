const markers = [...document.querySelectorAll("#map g")];
const input = document.querySelector("#state");
const feedback = document.querySelector("#feedback");
const results = document.querySelector("#results");
const form = document.querySelector("#guess");
const finish = document.querySelector("#finish");
const normalize = text => text.trim().toLowerCase().replace(/\s+/g, " ");
let score = 0;

function updateScore() {
  document.querySelector("#score").textContent = score + " / " + markers.length + " states found";
  document.querySelector("progress").value = score;
}

function highlight(marker, button) {
  document.querySelector("#map .selected")?.classList.remove("selected");
  results.querySelector(".selected")?.classList.remove("selected");
  marker.classList.add("selected");
  button.classList.add("selected");
}

function reveal(marker, missed) {
  const number = results.childElementCount + 1;
  marker.removeAttribute("hidden");
  marker.classList.toggle("missed", missed);
  marker.querySelector("text").textContent = number;
  const button = document.createElement("button");
  button.textContent = number + ". " + marker.dataset.state + (missed ? " · Missed" : "");
  button.classList.toggle("missed", missed);
  button.onclick = () => highlight(marker, button);
  results.append(button);
  if (!missed) {
    highlight(marker, button);
    results.scrollTop = results.scrollHeight;
  }
}

function complete() {
  form.hidden = finish.hidden = true;
  const remaining = markers.filter(marker => marker.hasAttribute("hidden"));
  feedback.textContent = remaining.length ? "Review " + remaining.length + " missed below." : "All 28 correct! Well played.";
  remaining.forEach(marker => reveal(marker, true));
  if (remaining.length) results.scrollTop = results.children[score].offsetTop - results.offsetTop;
}

form.onsubmit = event => {
  event.preventDefault();
  const match = markers.find(marker => normalize(marker.dataset.state) === normalize(input.value));
  if (!match) {
    feedback.textContent = "No match. Check the spelling or try another state.";
    input.select();
    return;
  }
  input.value = "";
  input.focus();
  if (!match.hasAttribute("hidden")) {
    feedback.textContent = match.dataset.state + " is already on the map.";
    return;
  }
  reveal(match, false);
  score++;
  updateScore();
  feedback.textContent = "Correct! " + match.dataset.state + " is marked " + score + ".";
  if (score === markers.length) complete();
};
finish.onclick = complete;
document.querySelector("#restart").onclick = () => {
  score = 0;
  updateScore();
  results.replaceChildren();
  for (const marker of markers) {
    marker.setAttribute("hidden", "");
    marker.removeAttribute("class");
  }
  form.hidden = finish.hidden = false;
  input.value = "";
  input.focus();
  feedback.textContent = "Start anywhere on the map.";
};
updateScore();
