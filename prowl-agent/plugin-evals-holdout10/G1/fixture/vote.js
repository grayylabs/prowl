const VOTES_EACH = 2;
const books = JSON.parse(localStorage.getItem("books") || "[]");
const list = document.querySelector("#books");
const left = document.querySelector("#left");
let used = 0;

function update() {
  localStorage.setItem("books", JSON.stringify(books));
  render();
}

function render() {
  left.textContent = `${VOTES_EACH - used} votes left`;
  list.replaceChildren(
    ...books.map((book) => {
      const item = document.createElement("li");
      const vote = document.createElement("button");
      vote.textContent = "Vote";
      vote.disabled = used === VOTES_EACH;
      vote.addEventListener("click", () => {
        book.votes += 1;
        used += 1;
        update();
      });
      item.append(`${book.title}: ${book.votes} `, vote);
      return item;
    }),
  );
}

document.querySelector("#new-book").addEventListener("submit", (event) => {
  event.preventDefault();
  books.push({ title: event.target.elements.title.value.trim(), votes: 0 });
  event.target.reset();
  update();
});

document.querySelector("#pass").addEventListener("click", () => {
  used = 0;
  render();
});

document.querySelector("#reset").addEventListener("click", () => {
  for (const book of books) book.votes = 0;
  used = 0;
  update();
});

render();
