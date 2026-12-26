#!/usr/bin/env node
/* Vignettes des livres fermés, fond transparent, prises dans la scène du site.
   Usage : node vignettes.mjs <adresse du site>/livres/ <livres (dossier du projet)> <python avec Pillow> */
import { createRequire } from 'node:module';
import { execFileSync } from 'node:child_process';
import fs from 'node:fs';
import path from 'node:path';

const { chromium } = createRequire('/')('playwright');
const [adresse, projet, python] = process.argv.slice(2);
const dossier = path.join(projet, 'vignettes');
fs.mkdirSync(dossier, { recursive: true });
const nav = await chromium.launch({ args: ['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader'] });
const page = await nav.newPage({ viewport: { width: 1280, height: 800 } });
await page.goto(adresse);
await page.evaluate(() => window.livresTest.pret);
const ids = await page.$$eval('#etagere button', (B) => B.map((b) => b.dataset.id));
for (const [i, id] of ids.entries()) {
  await page.locator('#etagere button').nth(i).click();
  await page.waitForFunction((x) => window.livresTest.scene.fiche?.id === x, id);
  const url = await page.evaluate(() => {
    const s = window.livresTest.scene, c = document.getElementById('scene');
    s.place = () => ({ left: 0, top: 0, width: 512, height: 512 });
    c.style.cssText = 'position:fixed;inset:auto;left:0;top:0;width:512px;height:512px';
    s.rendu.setPixelRatio(1); s.rendu.setSize(512, 512, false);
    s.vue = null; s.avancer(0);
    return c.toDataURL('image/png');
  });
  const png = path.join(dossier, `livre_${id}.png`);
  fs.writeFileSync(png, Buffer.from(url.split(',')[1], 'base64'));
  execFileSync(python, ['-c', 'import sys;from PIL import Image;Image.open(sys.argv[1]).save(sys.argv[1][:-3]+"webp",quality=90)', png]);
  fs.unlinkSync(png);
}
await nav.close();
