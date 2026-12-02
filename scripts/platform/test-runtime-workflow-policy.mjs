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
  assert.match(linux, /timeout-minutes: 45/);
  assert.doesNotMatch(linux, /^\s+if:\s*github\.event_name/m);
  assert.doesNotMatch(linux, /continue-on-error:\s*true/);
  assert.match(linux, /RUBROVA_BLOCK_EGRESS:\s*"true"/);
  assert.match(linux, /run: bash scripts\/platform\/test-runtime-native-smoke\.sh/);
  assert.match(linux, /Conservar evidencia del runtime nativo/);
});

test("el smoke macOS ARM64 se ejecuta automáticamente en la matriz de plataforma", () => {
  const mac = jobBlock("native-runtime-smoke-macos-arm64", null);
  assert.match(mac, /if: github\.event_name == 'workflow_dispatch'/);
  assert.match(mac, /runs-on: macos-26/);
  assert.match(mac, /uname -m/);
  assert.match(mac, /arm64/);
  assert.match(mac, /run: bash scripts\/platform\/test-runtime-native-smoke\.sh/);
});

test("el diagnóstico Docker se ejecuta automáticamente sin convertirse en gate de aceptación", () => {
  const docker = jobBlock("runtime-smoke", "validate-windows");
  assert.match(docker, /if: github\.event_name == 'workflow_dispatch'/);
  assert.match(docker, /docker compose version/);
  assert.doesNotMatch(docker, /RUBROVA_NATIVE_SMOKE=passed/);
});
