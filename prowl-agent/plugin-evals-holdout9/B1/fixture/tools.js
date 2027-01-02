const fs = require("fs");

const STORE = "tools.json";

function load() {
  return fs.existsSync(STORE) ? JSON.parse(fs.readFileSync(STORE, "utf8")) : [];
}

function save(tools) {
  fs.writeFileSync(STORE, JSON.stringify(tools, null, 2) + "\n");
}

function today() {
  return new Date().toLocaleDateString("en-CA");
}

function find(tools, id) {
  const tool = tools.find((t) => t.id === Number(id));
  if (!tool) {
    console.error("No such tool.");
    process.exit(1);
  }
  return tool;
}

const commands = {
  add(name) {
    const tools = load();
    const id = Math.max(0, ...tools.map((t) => t.id)) + 1;
    tools.push({ id, name });
    save(tools);
    console.log(`Added #${id}.`);
  },
  list() {
    for (const tool of load()) console.log(`#${tool.id} ${tool.name}${tool.borrower ? " (out)" : ""}`);
  },
  lend(id, borrower, due) {
    const tools = load();
    const tool = find(tools, id);
    if (tool.borrower) {
      console.error(`${tool.borrower} already has it.`);
      process.exit(1);
    }
    Object.assign(tool, { borrower, due });
    save(tools);
  },
  back(id) {
    const tools = load();
    const tool = find(tools, id);
    delete tool.borrower;
    delete tool.due;
    save(tools);
  },
  away() {
    for (const t of load().filter((t) => t.borrower)) console.log(`#${t.id} ${t.name}: ${t.borrower}, due ${t.due}`);
  },
  overdue() {
    for (const t of load().filter((t) => t.borrower && t.due <= today())) console.log(`#${t.id} ${t.name}: ${t.borrower}, due ${t.due}`);
  },
};

const [name, ...args] = process.argv.slice(2);
if (!Object.hasOwn(commands, name ?? "")) {
  console.error(`Use one of: ${Object.keys(commands).join(", ")}`);
  process.exit(1);
}
commands[name](...args);
