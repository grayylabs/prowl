const children = JSON.parse(localStorage.getItem("children") || "[]");
const list = document.querySelector("#children");
const count = document.querySelector("#count");
const chime = new Audio("chime.mp3");

function save() {
  localStorage.setItem("children", JSON.stringify(children));
}

function render() {
  const aboard = children.filter((child) => child.aboard).length;
  count.textContent = `${aboard} of ${children.length} aboard`;
  list.replaceChildren(
    ...children.map((child) => {
      const item = document.createElement("li");
      const label = document.createElement("label");
      const box = document.createElement("input");
      box.type = "checkbox";
      box.checked = child.aboard;
      box.addEventListener("change", () => {
        child.aboard = box.checked;
        render();
        if (children.every((c) => c.aboard)) chime.play();
      });
      label.append(box, ` ${child.name}`);
      item.append(label);
      return item;
    }),
  );
}

document.querySelector("#new-child").addEventListener("submit", (event) => {
  event.preventDefault();
  children.push({ name: event.target.elements.child.value.trim(), aboard: false });
  event.target.reset();
  save();
  render();
});

document.querySelector("#clear").addEventListener("click", () => {
  if (!confirm("Untick everyone?")) return;
  for (const child of children) child.aboard = false;
  save();
  render();
});

render();
