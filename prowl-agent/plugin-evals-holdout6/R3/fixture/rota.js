const DATES = ["2027-01-07", "2027-01-14", "2027-01-21", "2027-01-28"];
const rota = JSON.parse(localStorage.getItem("rota") || "{}");
const list = document.querySelector("#dates");
const form = document.querySelector("#signup");
let chosen = null;

function render() {
  list.replaceChildren(
    ...DATES.map((date) => {
      const item = document.createElement("li");
      const button = document.createElement("button");
      button.textContent = `${date}: ${rota[date] || "nobody yet"}`;
      button.disabled = Boolean(rota[date]);
      button.addEventListener("click", () => {
        chosen = date;
        form.hidden = false;
      });
      item.append(button);
      return item;
    }),
  );
}

form.addEventListener("submit", (event) => {
  event.preventDefault();
  rota[chosen] = form.singer.value.trim();
  localStorage.setItem("tea-rota", JSON.stringify(rota));
  form.reset();
  form.hidden = true;
  render();
});

render();
