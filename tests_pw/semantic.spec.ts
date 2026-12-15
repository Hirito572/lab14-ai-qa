import { test } from '@playwright/test';
import { pathToFileURL } from 'url';
import path from 'path';

const pageUrl = (name: string) => pathToFileURL(path.resolve(__dirname, '..', name)).href;

for (const demo of ['demo-v1.html', 'demo-v2.html']) {
  test(`семантик локатор — ${demo}`, async ({ page }) => {
    await page.goto(pageUrl(demo));
    await page.getByRole('button', { name: 'Нэвтрэх' }).click();
  });
}
