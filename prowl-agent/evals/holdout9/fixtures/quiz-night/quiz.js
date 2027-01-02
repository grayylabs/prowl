const ROUNDS = 6;
const night = { round: 1, teams: [] };
const scores = document.querySelector("#scores");
const round = document.querySelector("#round");
const next = document.querySelector("#next");

function save() {
  sessionStorage.setItem("night", JSON.stringify(night));
}

function addPoints(team, points) {
  team.points += points;
  save();
  render();
}

function render() {
  round.textContent = `Round ${night.round} of ${ROUNDS}`;
  next.disabled = night.round === ROUNDS;
  const order = [...night.teams].sort((a, b) => b.points - a.points);
  scores.replaceChildren(
    ...order.map((team) => {
      const row = document.createElement("tr");
      const name = document.createElement("td");
      const total = document.createElement("td");
      const entry = document.createElement("input");
      name.textContent = team.name;
      total.textContent = team.points;
      entry.type = "number";
      entry.min = "0";
      entry.addEventListener("change", () => addPoints(team, Number(entry.value)));
      row.append(name, total, entry);
      return row;
    }),
  );
}

document.querySelector("#new-team").addEventListener("submit", (event) => {
  event.preventDefault();
  night.teams.push({ name: event.target.team.value.trim(), points: 0 });
  event.target.reset();
  save();
  render();
});

next.addEventListener("click", () => {
  night.round += 1;
  save();
  render();
});

render();
