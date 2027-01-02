const TARGET = 90000;
const text = document.querySelector("#text");
const today = document.querySelector("#today");
const progress = document.querySelector("#progress");
let total = Number(localStorage.getItem("total") || 0);

function words(value) {
  return value.trim().split(/\s+/).filter(Boolean).length;
}

function render() {
  today.textContent = `${words(text.value)} words today`;
  progress.textContent = `${total} of ${TARGET} words, ${Math.round((total / TARGET) * 100)}%`;
}

text.addEventListener("input", render);

document.querySelector("#add").addEventListener("click", () => {
  total += words(text.value);
  localStorage.setItem("total", String(total));
  text.value = "";
  render();
});

render();
