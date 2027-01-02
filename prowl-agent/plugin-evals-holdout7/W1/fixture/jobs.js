const jobs = JSON.parse(localStorage.getItem("jobs") || "[]");
const list = document.querySelector("#jobs");
const count = document.querySelector("#count");
const form = document.querySelector("#new-job");

function save() {
  localStorage.setItem("jobs", JSON.stringify(jobs));
  render();
}

function render() {
  list.replaceChildren(
    ...jobs.map((job) => {
      const item = document.createElement("li");
      item.textContent = `${job.customer}: ${job.work}, £${job.price}`;
      if (!job.done) {
        const button = document.createElement("button");
        button.textContent = "Done";
        button.addEventListener("click", () => {
          job.done = true;
          save();
        });
        item.append(" ", button);
      }
      return item;
    }),
  );
  count.textContent = `${jobs.length} jobs left to do`;
}

form.addEventListener("submit", (event) => {
  event.preventDefault();
  jobs.push({
    customer: form.customer.value.trim(),
    work: form.work.value.trim(),
    price: Number(form.price.value),
    done: false,
  });
  form.reset();
  save();
});

render();
