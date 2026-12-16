const toolbar = document.querySelector(".toolbar");
const search = toolbar.querySelector("input");
const filters = toolbar.querySelectorAll("button");
const tiles = document.querySelectorAll(".tile");
const empty = document.querySelector("#empty");

function update(type) {
  const query = search.value.trim().toLowerCase();
  const day = query.match(/^(?:day\s*)?(\d+)$/);
  let count = 0;
  for (const button of filters) {
    button.setAttribute("aria-pressed", button.dataset.filter === type);
  }
  for (const tile of tiles) {
    tile.hidden = (type !== "all" && type !== tile.dataset.type)
      || (day ? tile.dataset.day !== "Day " + Number(day[1])
              : !tile.textContent.toLowerCase().includes(query));
    if (!tile.hidden) count++;
  }
  document.querySelector("#count").textContent = count + (count === 1 ? " project" : " projects");
  empty.hidden = count > 0;
}

for (const button of filters) {
  button.onclick = () => update(button.dataset.filter);
}
search.oninput = () => update(toolbar.querySelector('[aria-pressed="true"]').dataset.filter);
empty.querySelector("button").onclick = () => {
  search.value = "";
  update("all");
  search.focus();
};
toolbar.hidden = false;
window.addEventListener("pageshow", () => search.oninput());
