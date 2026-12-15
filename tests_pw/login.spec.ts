import { test, expect } from '@playwright/test';
import { pathToFileURL } from 'node:url';
import path from 'node:path';

const demoFile = process.env.DEMO || 'demo-v1.html';
const demoUrl = pathToFileURL(path.resolve(process.cwd(), demoFile)).href;

test('id локатор — demo-v1.html', async ({ page }) => {
  await page.goto(demoUrl);
  await page.locator('#loginBtn').click();
  await expect(page.locator('button')).toHaveCount(1);
});

test('self-healing локатор (healed) — demo-v2.html', async ({ page }) => {
  await page.goto(demoUrl);
  await page.locator('button.btn-primary[type="submit"]').click();
  await expect(page.locator('button')).toHaveCount(1);
});

test('семантик локатор — getByRole нэвтрэх товч', async ({ page }) => {
  await page.goto(demoUrl);
  await page.getByRole('button', { name: 'Нэвтрэх' }).click();
  await expect(page.getByRole('button', { name: 'Нэвтрэх' })).toBeVisible();
});
