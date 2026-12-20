import { test } from '@playwright/test';
import { pathToFileURL } from 'url';
import path from 'path';

// demo файлыг file:// URL болгоно (зам дахь зай, кирилл үсгийг зөв кодлоно)
const pageUrl = (name: string) => pathToFileURL(path.resolve(__dirname, '..', name)).href;

// Аль хуудсыг шалгахаа орчны хувьсагчаар сольно:
//   DEMO=demo-v2.html npx playwright test
const DEMO = process.env.DEMO ?? 'demo-v1.html';

test(`id локатор — ${DEMO}`, async ({ page }) => {
  await page.goto(pageUrl(DEMO));
  await page.locator('#loginBtn').click();
});

// Ажил 3. CSS сонголтыг v2 дээр, үүрэг ба нэрийг semantic.spec.ts дотор шалгана.


test('AI-аас санал болгосон CSS locator — demo-v2.html', async ({ page }) => {
  await page.goto(pageUrl('demo-v2.html'));
  // AI-ийн санал: шинэ DOM дахь form болон товчийн тогтвортой CSS class.
  await page.locator('form.auth-form button.btn-primary').click();
});
