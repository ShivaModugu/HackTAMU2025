const { spawn } = require("node:child_process");
const fs = require("node:fs");
const path = require("node:path");

const root = path.resolve(__dirname, "..");
const backendDirectory = path.join(root, "backend");
const localPython = process.platform === "win32"
  ? path.join(root, ".venv", "Scripts", "python.exe")
  : path.join(root, ".venv", "bin", "python");
const nextCli = path.join(root, "node_modules", "next", "dist", "bin", "next");

let stopping = false;
let exitCode = 0;
const children = [];

function stop(code) {
  if (stopping) {
    return;
  }

  stopping = true;
  exitCode = code;
  for (const child of children) {
    if (!child.killed) {
      child.kill();
    }
  }
}

function startProcess(command, args, name, cwd, env) {
  const child = spawn(command, args, {
    cwd,
    env,
    stdio: "inherit",
  });
  children.push(child);

  child.once("error", (error) => {
    console.error(`Could not start ${name}: ${error.message}`);
    stop(1);
  });
  child.once("exit", (code, signal) => {
    if (!stopping) {
      console.error(`${name} exited${signal ? ` after ${signal}` : ` with code ${code}`}.`);
      stop(code || 1);
    }
  });

  return child;
}

async function waitForBackend() {
  for (let attempt = 0; attempt < 60; attempt += 1) {
    if (stopping) {
      throw new Error("The Flask backend stopped before becoming ready.");
    }

    try {
      const response = await fetch("http://127.0.0.1:5000/", {
        signal: AbortSignal.timeout(1000),
      });
      if (response.ok) {
        console.log("Flask backend is ready at http://127.0.0.1:5000");
        return;
      }
    } catch {
      await new Promise((resolve) => setTimeout(resolve, 500));
    }
  }

  throw new Error("Flask backend did not become ready within 30 seconds.");
}

async function main() {
  if (!fs.existsSync(nextCli)) {
    throw new Error("Next.js is not installed. Run npm ci first.");
  }

  let pythonCommand;
  let pythonArgs = [];
  if (process.env.PYTHON) {
    pythonCommand = process.env.PYTHON;
  } else if (fs.existsSync(localPython)) {
    pythonCommand = localPython;
  } else if (process.platform === "win32") {
    pythonCommand = "py";
    pythonArgs = ["-3"];
  } else {
    pythonCommand = "python3";
  }

  console.log("Starting Flask backend...");
  startProcess(
    pythonCommand,
    [...pythonArgs, "app.py"],
    "Flask backend",
    backendDirectory,
    { ...process.env, PYTHONUNBUFFERED: "1" },
  );

  await waitForBackend();
  if (stopping) {
    return;
  }

  console.log("Starting Next.js...");
  startProcess(
    process.execPath,
    [nextCli, "dev", "--webpack"],
    "Next.js",
    root,
    process.env,
  );
}

process.once("SIGINT", () => stop(130));
process.once("SIGTERM", () => stop(143));

main().catch((error) => {
  console.error(error.message);
  stop(1);
});

process.on("beforeExit", () => {
  process.exitCode = exitCode;
});
