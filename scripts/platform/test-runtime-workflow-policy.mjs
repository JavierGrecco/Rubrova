import assert from "node:assert/strict";
import { readFileSync } from "node:fs";
import test from "node:test";

const workflowPath = new URL("../../.github/workflows/platform-extension.yml", import.meta.url);
const workflow = readFileSync(workflowPath, "utf8");

function jobBlock(name, nextName) {
  const start = workflow.indexOf(`  ${name}:\n`);
  assert.notEqual(start, -1, `No existe el job ${name}`);
  const end = nextName
    ? workflow.indexOf(`  ${nextName}:\n`, start + 1)
    : workflow.length;
  assert.ok(end > start, `No se pudo delimitar el job ${name}`);
  return workflow.slice(start, end);
}

test("el smoke nativo Linux es el gate funcional automático y bloqueante", () => {
  const linux = jobBlock("native-runtime-smoke", "runtime-smoke");
  assert.match(linux, /name: Smoke de servidor nativo sin Docker \(Linux x86_64\)/);
  assert.match(linux, /runs-on: ubuntu-24\.04/);
  assert.match(linux, /needs: \[validate, build-fork\]/);
  assert.match(linux, /timeout-minutes: 30/);
  assert.match(linux, /cancel-in-progress:\s*false/,
    "Una actualización de la rama no debe cancelar un smoke nativo que ya está ejecutándose.");
  assert.doesNotMatch(linux, /^\s+if:\s*github\.event_name/m);
  assert.doesNotMatch(linux, /continue-on-error:\s*true/);
  assert.match(linux, /RUBROVA_BLOCK_EGRESS:\s*"true"/);
  assert.ok(linux.includes("python3 scripts/platform/run_with_process_tree_timeout.py"));
  assert.ok(linux.includes("--timeout-seconds 1080 --grace-seconds 20 --heartbeat-seconds 30"));
  assert.ok(linux.includes("-- bash scripts/platform/test-runtime-native-smoke.sh"));
  assert.match(linux, /Conservar evidencia del runtime nativo/);
});

test("el smoke macOS ARM64 queda disponible como aceptación manual optativa", () => {
  assert.match(
    workflow,
    /workflow_dispatch:\s*\n\s*inputs:\s*\n\s*run_macos_smoke:[\s\S]*?type: boolean[\s\S]*?default: false/
  );
  const mac = jobBlock("native-runtime-smoke-macos-arm64", null);
  assert.match(mac, /^    if: github\.event_name == 'workflow_dispatch' && inputs\.run_macos_smoke == true$/m);
  assert.match(mac, /runs-on: macos-26/);
  assert.match(mac, /needs: \[validate, build-fork\]/);
  assert.match(mac, /uname -m/);
  assert.match(mac, /arm64/);
  assert.match(mac, /run: bash scripts\/platform\/test-runtime-native-smoke\.sh/);
});

test("el diagnóstico Docker ejecuta el mismo probe de costo sin despacho antes de revisar la persistencia", () => {
  const docker = jobBlock("runtime-smoke", "validate-windows");
  assert.ok(docker.includes('RUBROVA_UI_TEST_LOGIN: "true"'));
  assert.ok(docker.includes('RUBROVA_UI_VERIFY_FIFO_COST: "true"'));
  assert.ok(docker.includes("run: bash scripts/platform/test-runtime-smoke.sh"));
});

test("el diagnóstico Docker se ejecuta automáticamente sin convertirse en gate de aceptación", () => {
  const docker = jobBlock("runtime-smoke", "validate-windows");
  assert.doesNotMatch(docker, /^    if:/m);
  assert.match(docker, /docker compose version/);
  assert.doesNotMatch(docker, /RUBROVA_NATIVE_SMOKE=passed/);
});
