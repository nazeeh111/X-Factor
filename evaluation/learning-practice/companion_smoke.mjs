// End-to-end check of the optional Study companion with Node 22+ and headless Chrome.
import assert from "node:assert/strict";
import { spawn, spawnSync } from "node:child_process";
import { once } from "node:events";
import { appendFileSync, existsSync, mkdirSync, mkdtempSync, readFileSync, rmSync, writeFileSync } from "node:fs";
import { join } from "node:path";
import { setTimeout as sleep } from "node:timers/promises";
import { fileURLToPath } from "node:url";

const root = fileURLToPath(new URL("../../", import.meta.url));
const example = join(root, "examples/plug-in");

async function waitFor(description, check) {
  const deadline = Date.now() + 22000;
  do {
    const result = await check();
    if (result) return result;
    await sleep(100);
  } while (Date.now() < deadline);
  throw new Error(`Timed out waiting for ${description}`);
}

// Use a fresh browser profile so Chrome never opens or contacts a user's session.
async function visit(browser, work, url, usePage) {
  const profile = join(work, "chrome");
  const chrome = spawn(browser, ["--headless", "--disable-background-networking", "--disable-dev-shm-usage",
    "--no-first-run", "--no-default-browser-check", "--remote-debugging-port=0",
    `--user-data-dir=${profile}`, url], { stdio: "ignore" });
  const exited = once(chrome, "exit");
  const sockets = [];
  try {
    await once(chrome, "spawn");
    const portFile = join(profile, "DevToolsActivePort");
    await Promise.race([waitFor("Chrome's debug port", () => existsSync(portFile)),
      exited.then(() => { throw new Error("Chrome exited before it could open the page"); })]);
    const port = readFileSync(portFile, "utf8").split("\n")[0];
    async function attach(pageUrl) {
      const tab = await waitFor("the companion tab", async () => {
        const tabs = await (await fetch(`http://127.0.0.1:${port}/json/list`)).json();
        return tabs.find(target => target.type === "page" && target.url === pageUrl);
      });
      const socket = new WebSocket(tab.webSocketDebuggerUrl);
      sockets.push(socket);
      await once(socket, "open");
      let id = 0;
      return async expression => {
        const request = ++id;
        socket.send(JSON.stringify({ id: request, method: "Runtime.evaluate",
          params: { expression, returnByValue: true, userGesture: true } }));
        for (;;) {
          const [event] = await once(socket, "message", { signal: AbortSignal.timeout(5000) });
          const reply = JSON.parse(event.data);
          if (reply.id !== request) continue;
          assert.ok(!reply.error && !reply.result.exceptionDetails, JSON.stringify(reply));
          return reply.result.result.value;
        }
      };
    }
    await usePage(await attach(url), attach);
  } finally {
    for (const socket of sockets) socket.close();
    if (chrome.pid && chrome.exitCode === null && chrome.signalCode === null) {
      chrome.kill();
      await exited;
    }
  }
}

async function main() {
  const validation = join(root, ".validation");
  mkdirSync(validation, { recursive: true });
  const project = mkdtempSync(join(validation, "study-companion-"));
  const run = join(project, "route");
  const log = join(project, "opened.txt");
  const env = { ...process.env, BROWSER: `"${process.execPath}" "${fileURLToPath(import.meta.url)}" --capture %s`,
    XF_SMOKE_OPENED: log };
  function call(command, args, input) {
    const result = spawnSync(command, args, { cwd: project, env, encoding: "utf8", input, timeout: 30000 });
    if (result.error) throw result.error;
    assert.equal(result.status, 0, result.stderr);
    return result;
  }
  const research = (...args) => call(join(root, "research"), args);
  const opens = () => existsSync(log) ? readFileSync(log, "utf8").trim().split("\n") : [];
  const routes = JSON.parse(readFileSync(join(example, "controls.json"))).cases;
  const start = (folder, ...args) => JSON.parse(research("--native", "--config", join(project, "native.json"),
    "--goal-file", join(example, "objective.txt"), "--run", folder, ...args).stdout);
  const resume = folder => JSON.parse(research("--resume", folder).stdout);
  const submit = (folder, packet, index = 0) => {
    const fixture = routes[index];
    const result = call("python3", [join(root, "xfactor.py"), "submit", folder, "-"], JSON.stringify({
      request_id: packet.request_id, strategy: "Check the route and its lower bound.",
      claim: fixture.name, certificate: fixture.certificate
    }));
    assert.equal(JSON.parse(result.stdout).status, fixture.expected_status);
    return result.stderr;
  };
  const managed = [];
  try {
    const setup = research("--setup", "--project", project, "--learning", "throughout",
      "--involvement", "autonomous", "--study-open", "auto", "--no-vault", "--stack-tool", "none");
    assert.equal(JSON.parse(setup.stdout).study_open, "auto");
    const config = JSON.parse(readFileSync(join(example, "config.json")));
    delete config.model;
    config.workdir = config.evidence_root = example;
    config.verifier_scope = "claim"; // Keep the investigation active after a checked subclaim.
    writeFileSync(join(project, "native.json"), JSON.stringify(config));

    managed.push(run);
    const first = start(run);
    submit(run, first, 2); // Feasible path falsely claimed optimal.
    assert.deepEqual(opens(), [], "A new run and a rejected certificate should keep Study closed");
    const notice = submit(run, resume(run));
    assert.match(notice, /Study: http:\/\/127\.0\.0\.1:/, notice);
    const target = await waitFor("the first checked finding to open", () => opens()[0]);
    const url = new URL(target);
    assert.equal(url.hostname, "127.0.0.1");
    assert.match(url.pathname, /\/study\/2$/);
    assert.match(url.searchParams.get("version") ?? "", /^[a-f0-9]{64}$/);
    assert.ok(notice.includes(target), "The submission should print the fallback deep link");

    await visit(process.argv[2] || "google-chrome", project, target, async (evaluate, attach) => {
      await waitFor("the checked exercise", () => evaluate(
        "document.querySelector('h1')?.innerText === 'Teach it back' && !!document.querySelector('#answer')"));
      await evaluate("document.querySelector('#answer').value = 'My unfinished explanation'");
      const later = resume(run);
      submit(run, later, 1); // A second valid certificate shifts every potential by -11.
      await waitFor("an update in the open exercise", () => evaluate(
        "!!document.querySelector('#research-update:not([hidden]) a')"));
      assert.equal(await evaluate("document.querySelector('#answer').value"), "My unfinished explanation");
      assert.equal(await evaluate("location.href"), target);
      const deskUrl = await evaluate("document.querySelector('#research-update a').href");
      await evaluate("document.querySelector('#research-update a').click()");
      const desk = await attach(deskUrl);
      await waitFor("both checked findings", () => desk(
        "document.querySelectorAll('#checked-findings a.row-link').length === 2"));
      research("--resume", run, "--context-attempt", "2", "--context", "Check the route under changed costs.");
      await waitFor("the desk to withdraw the superseded finding without a reload", () => desk(
        "document.querySelectorAll('#checked-findings a.row-link').length === 1 && " +
        "document.querySelector('#checked-findings a.row-link').getAttribute('href') === 'study/3'"));
      assert.equal(await evaluate("document.querySelector('#answer').value"), "My unfinished explanation");
      assert.deepEqual(opens(), [target], "Later findings and resume should reuse the existing window");
    });
    research("--study", run, "--stop");
    await waitFor("the stopped listener", async () => {
      try { await fetch(target, { signal: AbortSignal.timeout(1000) }); return false; }
      catch (error) { return error.cause?.code === "ECONNREFUSED"; }
    });
    managed.pop();

    const quiet = join(project, "no-learning");
    managed.push(quiet);
    submit(quiet, start(quiet, "--learning", "off", "--steps", "1"));
    resume(quiet);
    assert.deepEqual(opens(), [target], "An accepted certificate with learning off should keep Study closed");

    const atEnd = join(project, "at-end");
    managed.push(atEnd);
    submit(atEnd, start(atEnd, "--learning", "end", "--steps", "2"));
    const lastPacket = resume(atEnd);
    assert.deepEqual(opens(), [target], "End-only learning should wait while research is active");
    const closingNotice = submit(atEnd, lastPacket, 1);
    assert.match(closingNotice, /Study: http:\/\/127\.0\.0\.1:/, closingNotice);
    const finalTarget = await waitFor("the closing checkpoint to open Study", () => opens()[1]);
    assert.ok(closingNotice.includes(finalTarget));
    assert.match(new URL(finalTarget).pathname, /\/study\/[12]$/);
    resume(atEnd);
    assert.deepEqual(opens(), [target, finalTarget], "Resuming a completed run should not repeat the opening");
    research("--setup", "--project", project, "--study-open", "manual");
    const manual = join(project, "manual");
    managed.push(manual);
    submit(manual, start(manual, "--steps", "1"));
    resume(manual);
    assert.deepEqual(opens(), [target, finalTarget], "Manual opening should respect the saved project choice");
    console.log("Checked automatic Study timing, evidence-linked Chrome exercise, live updates, draft preservation, same-run reuse, learning off, end-only delivery, and local shutdown.");
  } finally {
    try {
      for (const folder of managed.reverse()) {
        if (existsSync(join(folder, "state.json"))) research("--study", folder, "--stop");
      }
    } finally {
      rmSync(project, { recursive: true, force: true, maxRetries: 4 });
    }
  }
}

if (process.argv[2] === "--capture") {
  appendFileSync(process.env.XF_SMOKE_OPENED, process.argv[3] + "\n");
} else {
  await main();
}
