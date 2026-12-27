// Example app profile for Harbor, an invented account-management app (see example.md).
// A profile exports a function that takes the capture library, so it works from any folder:
//   const app = require('../profiles/harbor.cjs')(lib);
// After each navigation, wait for an element that only the loaded screen shows. Playwright's
// 'networkidle' never comes in an app that uses long polling.
module.exports = (cap) => {
  const baseUrl = 'http://localhost:3000/';

  /** Go to the app and sign in when the login form shows. */
  async function login(page, { username = 'demo', password = 'demo' } = {}) {
    await page.goto(baseUrl);
    await page.locator('#login-form:visible, #main-menu:visible').first().waitFor();
    if (!(await page.locator('#login-form').isVisible())) return;
    await page.fill('#username', username);
    await page.fill('#password', password);
    await page.locator('#login-form').getByRole('button', { name: 'Sign in' }).click();
    await page.locator('#main-menu').waitFor();
  }

  /** Launch the browser, reuse or create a signed-in session, and return { browser, context, page }. */
  async function open({ statePath, ...launchOpts } = {}) {
    const s = await cap.launch({ ...launchOpts, storageState: statePath });
    await login(s.page);
    if (statePath) await cap.saveState(s.context, statePath);
    return s;
  }

  /** Open an account on a tab (for example 'overview', 'contracts') and close the sync dialog if it opens. */
  async function openAccountTab(page, accountId, tab) {
    await page.goto(`${baseUrl}accounts/${accountId}/${tab}`);
    await page.locator(`#account-${tab}`).waitFor();
    await cap.settle(page);
    const close = page.locator('dialog[open] [data-action="close"]');
    if (await close.count()) {
      await close.first().click();
      console.log(`  closed open dialog on account ${accountId} tab ${tab}`);
    }
  }

  const REPORTS = ['revenue', 'renewals', 'pipeline'];

  /** Open a report: revenue, renewals or pipeline. */
  async function openReport(page, report) {
    if (!REPORTS.includes(report)) throw new Error(`openReport: unknown report "${report}"; use ${REPORTS.join(', ')}`);
    await page.goto(`${baseUrl}reports/${report}`);
    await page.locator('th:visible').first().waitFor();
    await cap.settle(page);
  }

  /** Open the Edit window for an account. */
  async function editAccount(page, accountId) {
    await openAccountTab(page, accountId, 'overview');
    await page.getByRole('button', { name: 'Edit' }).click();
    await page.locator('dialog[open]').waitFor();
  }

  return { baseUrl, login, open, openAccountTab, openReport, editAccount };
};
