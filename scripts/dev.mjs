import { spawn, spawnSync } from "node:child_process";
import { existsSync } from "node:fs";
import { writeFileSync } from "node:fs";
import { createServer } from "node:net";
import { delimiter, dirname, resolve } from "node:path";
import { fileURLToPath } from "node:url";

const root = resolve(dirname(fileURLToPath(import.meta.url)), "..");
const windows = process.platform === "win32";
const venvPython = resolve(root, windows ? ".venv/Scripts/python.exe" : ".venv/bin/python");

function run(executable, args) {
  const result = spawnSync(executable, args, { cwd: root, stdio: "inherit", windowsHide: true });
  return result.status === 0;
}

if (!existsSync(venvPython)) {
  const candidates = windows ? [["py", ["-3"]], ["python", []]] : [["python3", []], ["python", []]];
  let created = false;
  for (const [executable, prefix] of candidates) {
    if (run(executable, [...prefix, "-m", "venv", ".venv"])) { created = true; break; }
  }
  if (!created || !existsSync(venvPython)) {
    console.error("Could not create .venv. Install Python 3.10 or newer, then run npm run dev again.");
    process.exit(1);
  }
}

const marker = resolve(root, ".venv/.jclipper-deps-installed");
if (!existsSync(marker)) {
  console.log("Installing JClipper Python dependencies (first run only)...");
  if (!run(venvPython, ["-m", "pip", "install", "-r", "requirements.txt"])) process.exit(1);
  try { writeFileSync(marker, "installed\n"); } catch {}
}

async function isPortFree(port) {
  return new Promise((resolveFree) => {
    const server = createServer();
    server.once("error", () => resolveFree(false));
    server.listen(port, "127.0.0.1", () => server.close(() => resolveFree(true)));
  });
}

let port = process.env.PORT ? Number(process.env.PORT) : 8765;
if (!process.env.PORT && !(await isPortFree(port))) port = 8766;
if (!(await isPortFree(port))) {
  console.error(`Port ${port} is already in use. Set PORT to choose another one.`);
  process.exit(1);
}

const child = spawn(venvPython, ["-u", "app/server.py"], {
  cwd: root,
  stdio: "inherit",
  windowsHide: true,
  env: {
    ...process.env,
    PATH: `${dirname(venvPython)}${delimiter}${process.env.PATH || ""}`,
    PORT: String(port),
    HOST: "127.0.0.1",
  },
});
for (const signal of ["SIGINT", "SIGTERM"]) process.on(signal, () => child.kill(signal));
child.on("error", (error) => { console.error(`Could not start JClipper: ${error.message}`); process.exitCode = 1; });
child.on("exit", (code) => { process.exitCode = code ?? 0; });
