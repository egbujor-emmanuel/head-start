// Draws every icon size from public/icon.svg.
import sharp from "sharp";
import { readFileSync } from "node:fs";
const svg = readFileSync("public/icon.svg", "utf8"), square = svg.replace(' rx="7"', "");
// Phones crop a maskable icon to a circle, so its mark sits inside the middle 80%.
const safe = square.replace(/(<rect[^>]*>)(.*)<\/svg>/, '$1<g transform="translate(16 16) scale(.72) translate(-17.5 -16)">$2</g></svg>');
const draw = (from, size, name) => sharp(Buffer.from(from), { density: 72 * size / 16 }).resize(size, size).png({ palette: true }).toFile(`public/${name}.png`);
await Promise.all([draw(svg, 192, "icon-192"), draw(svg, 512, "icon-512"), draw(safe, 512, "icon-maskable-512"), draw(square, 180, "apple-touch-icon")]);
