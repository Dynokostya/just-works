#!/usr/bin/env node
// Names each tool the skill needs that is missing or outdated, with the command that installs it.
// Usage: node check_setup.js
// Exit codes: 0 everything is installed; 1 something is missing.
'use strict';

const fs = require('fs');
const os = require('os');
const path = require('path');
const { spawnSync } = require('child_process');
const pins = require('./package.json').dependencies;

const CACHE = path.join(os.homedir(), '.cache', 'business-documentation');
const INSTALL_BROWSER = `npx --prefix "${CACHE}" playwright install chromium`;
const MAC_SOFFICE = '/Applications/LibreOffice.app/Contents/MacOS/soffice';

let missing = 0;
function report(part, fix) {
  missing += 1;
  console.log(`MISSING ${part}\n  ${fix}`);
}

const installed = (command) => !spawnSync(command, ['--version'], { stdio: 'ignore' }).error;

function packageVersion(name) {
  try {
    return require(path.join(CACHE, 'node_modules', name, 'package.json')).version;
  } catch {
    return null;
  }
}

async function main() {
  if (Number(process.versions.node.split('.')[0]) < 22) {
    report(`Node.js 22 or later, because this is ${process.versions.node}`, 'https://nodejs.org/en/download');
  }

  if (Object.entries(pins).some(([name, version]) => packageVersion(name) !== version)) {
    // Each Playwright version needs its own browser build, so the browser follows the packages.
    const files = ['package.json', 'package-lock.json'].map((f) => `"${path.join(__dirname, f)}"`).join(' ');
    report('Node packages and browser', `mkdir -p "${CACHE}" && cp ${files} "${CACHE}" && npm ci --prefix "${CACHE}" && ${INSTALL_BROWSER}`);
  } else {
    try {
      const { chromium } = require(path.join(CACHE, 'node_modules', 'playwright'));
      await (await chromium.launch()).close();
    } catch (e) {
      // Playwright's own advice for a missing browser leaves out --prefix and can fetch another version's build.
      const absent = e.message.includes("Executable doesn't exist");
      report('browser that takes the screenshots', absent ? INSTALL_BROWSER : e.message);
    }
  }

  if (!fs.existsSync(MAC_SOFFICE) && !installed('soffice')) {
    report('LibreOffice', process.platform === 'darwin' ? 'brew install --cask libreoffice' : 'sudo apt install libreoffice');
  }
  if (!installed('uv')) report('uv', 'https://docs.astral.sh/uv/getting-started/installation/');

  if (!missing) console.log('OK: everything is installed');
  process.exitCode = missing ? 1 : 0;
}

main();
