import * as THREE from "three";

export const COLOR = { turf: "#1d6140", mown: "#236d48", zone: "#144a30", paint: "#ffffff", know: "#ffd23c", ink: "#14231b", mates: "#0d3524", matesCloth: "#2f8055", offense: "#e6e8e2", offenseCloth: "#8fb0a0", knowCloth: "#f3f2ea", ball: "#8a4b28" } as const;
export type Pose = "stance" | "burst" | "block" | "passer" | "back";
const POSES: Pose[] = ["stance", "burst", "block", "passer", "back"];
const UNIT = 1 / 12000;
/** Metres to yards, a touch larger than life so the players read on a phone. */
const SIZE = 1.0936 * 1.16;

function unpack(buffer: ArrayBuffer): THREE.BufferGeometry {
  const [n, faces] = new Uint32Array(buffer, 0, 2);
  const p = new Int16Array(buffer, 8, n * 3), nm = new Int8Array(buffer, 8 + n * 6, n * 3), cloth = new Int8Array(buffer, 8 + n * 9, n), at = 8 + n * 10 + ((4 - ((n * 10) % 4)) % 4);
  const position = new Float32Array(n * 3), normal = new Float32Array(n * 3);
  for (let i = 0; i < n * 3; i += 3) {
    position.set([p[i] * UNIT * SIZE, p[i + 2] * UNIT * SIZE, -p[i + 1] * UNIT * SIZE], i);
    normal.set([nm[i] / 127, nm[i + 2] / 127, -nm[i + 1] / 127], i);
  }
  const g = new THREE.BufferGeometry();
  g.setAttribute("position", new THREE.BufferAttribute(position, 3));
  g.setAttribute("normal", new THREE.BufferAttribute(normal, 3));
  g.setAttribute("cloth", new THREE.BufferAttribute(Float32Array.from(cloth, (v) => v / 127), 1));
  g.setIndex(new THREE.BufferAttribute(new Uint16Array(buffer.slice(at, at + faces * 6)), 1));
  g.computeBoundingSphere();
  return g;
}

export async function loadPoses(): Promise<Record<Pose, THREE.BufferGeometry>> {
  const all = await Promise.all(POSES.map(async (name) => {
    const r = await fetch(`/players/${name}.bin`);
    if (!r.ok) throw new Error(`player ${name} did not load: ${r.status}`);
    return [name, unpack(await r.arrayBuffer())] as const;
  }));
  return Object.fromEntries(all) as Record<Pose, THREE.BufferGeometry>;
}

const CLOTH_VERTEX = "attribute float cloth;\nvarying float vCloth;", CLOTH_TINT = "diffuseColor.rgb = mix(diffuseColor.rgb, uCloth, smoothstep(-fwidth(vCloth), fwidth(vCloth), vCloth));";
/** Moulded plastic with the trousers painted a second colour. */
export function plastic(color: string, cloth = color): THREE.MeshPhysicalMaterial {
  const m = new THREE.MeshPhysicalMaterial({ color, roughness: 0.42, clearcoat: 0.55, clearcoatRoughness: 0.28 });
  if (cloth !== color) m.onBeforeCompile = (s) => {
    s.uniforms.uCloth = { value: new THREE.Color(cloth) };
    s.vertexShader = s.vertexShader.replace("#include <common>", `#include <common>\n${CLOTH_VERTEX}`).replace("#include <begin_vertex>", "#include <begin_vertex>\nvCloth = cloth;");
    s.fragmentShader = s.fragmentShader.replace("#include <common>", "#include <common>\nvarying float vCloth;\nuniform vec3 uCloth;").replace("#include <color_fragment>", `#include <color_fragment>\n${CLOTH_TINT}`);
  };
  return m;
}

export interface FillMaterial extends THREE.MeshPhysicalMaterial { userData: { fill: { value: number } } }
/** Clear plastic that fills with yellow from the base up. 0 is guessing, 1 is knowing. */
export function fillable(fill: number): FillMaterial {
  const m = new THREE.MeshPhysicalMaterial({ color: COLOR.know, roughness: 0.4, clearcoat: 0.6, clearcoatRoughness: 0.25, transparent: true }) as FillMaterial;
  m.userData = { fill: { value: fill } };
  m.onBeforeCompile = (s) => {
    s.uniforms.uFill = m.userData.fill; s.uniforms.uCloth = { value: new THREE.Color(COLOR.knowCloth) };
    s.vertexShader = s.vertexShader.replace("#include <common>", `#include <common>\nvarying float vUp;\n${CLOTH_VERTEX}`).replace("#include <begin_vertex>", "#include <begin_vertex>\nvUp = position.y; vCloth = cloth;");
    s.fragmentShader = s.fragmentShader.replace("#include <common>", "#include <common>\nvarying float vUp;\nvarying float vCloth;\nuniform float uFill;\nuniform vec3 uCloth;")
      .replace("#include <color_fragment>", `#include <color_fragment>
        ${CLOTH_TINT}
        float full = step(vUp, uFill * 2.6 - 0.12);
        float rim = pow(1.0 - abs(dot(normalize(vNormal), normalize(vViewPosition))), 1.6);
        diffuseColor = mix(vec4(vec3(1.0), 0.20 + 0.72 * rim), diffuseColor, full);`);
  };
  return m;
}

/** Paint fades out where the page puts words, so lines never run through a sentence. Shares are of the drawing, from the top left. */
export const clearing = { uRoom: { value: new THREE.Vector4(0, 0, 1, 1) }, uView: { value: new THREE.Vector2(1, 1) } };
function painted(m: THREE.MeshLambertMaterial): THREE.MeshLambertMaterial {
  m.transparent = true;
  m.onBeforeCompile = (s) => {
    Object.assign(s.uniforms, clearing);
    s.fragmentShader = s.fragmentShader.replace("#include <common>", "#include <common>\nuniform vec4 uRoom;\nuniform vec2 uView;").replace("#include <opaque_fragment>", `#include <opaque_fragment>
      vec2 at = vec2(gl_FragCoord.x / uView.x, 1.0 - gl_FragCoord.y / uView.y);
      float open = smoothstep(uRoom.x - 0.03, uRoom.x + 0.13, at.x + step(uRoom.x, 0.0)) * smoothstep(uRoom.y - 0.05, uRoom.y + 0.03, at.y + step(uRoom.y, 0.0)) * (1.0 - smoothstep(uRoom.w - 0.02, uRoom.w + 0.05, at.y));
      gl_FragColor.a *= mix(0.02, 1.0, open);`);
  };
  return m;
}
/** The light on flat ground adds up to 1.72, so its colours start that much darker and land on the design tokens. */
const LIT = 1 / 1.72;
export const ground = (color: string, more: THREE.MeshLambertMaterialParameters = {}) => { const c = new THREE.Color(color).multiplyScalar(LIT); return new THREE.MeshLambertMaterial({ color: c, emissive: c, emissiveIntensity: 0.4, ...more }); };

const digits = (text: string, turn: number, size: number) => {
  const c = document.createElement("canvas"); c.width = 1024; c.height = 512;
  const g = c.getContext("2d")!; g.fillStyle = "#fff"; g.font = "700 428px Saira, 'Arial Narrow', sans-serif"; g.textAlign = "center"; g.textBaseline = "middle"; g.fillText(text, 512, 276, 1000);
  const map = new THREE.CanvasTexture(c); map.anisotropy = 8; map.colorSpace = THREE.SRGBColorSpace;
  const m = new THREE.Mesh(new THREE.PlaneGeometry(size * 2, size), painted(ground("#ffffff", { map, emissiveMap: map, depthWrite: false })));
  m.rotation.set(-Math.PI / 2, 0, turn); m.receiveShadow = true; m.renderOrder = 2;
  return m;
};

/** The field. Its painted numbers are the chance of a pass: x = chance - 50, in yards. */
export function field(): THREE.Group {
  const g = new THREE.Group(), W = 27, L = 50, quad = new THREE.PlaneGeometry(1, 1).rotateX(-Math.PI / 2);
  const flat = (color: string, spots: [x: number, z: number, w: number, d: number][], y: number, order: number) => {
    const m = new THREE.InstancedMesh(quad, (order ? painted : (m: THREE.MeshLambertMaterial) => m)(ground(color, { depthWrite: y === 0, polygonOffset: true, polygonOffsetFactor: -order, polygonOffsetUnits: -order })), spots.length);
    const o = new THREE.Object3D();
    spots.forEach(([x, z, w, d], i) => { o.position.set(x, y, z); o.scale.set(w, 1, d); o.updateMatrix(); m.setMatrixAt(i, o.matrix); });
    m.receiveShadow = true; m.renderOrder = order; m.frustumCulled = false; g.add(m); return m;
  };
  flat(COLOR.turf, [[0, 0, 700, 500]], 0, 0);
  flat(COLOR.mown, Array.from({ length: 10 }, (_, i) => [-L + 10 * i + 7.5, 0, 5, 2 * W]), 0.002, 1);
  flat(COLOR.zone, [[-L - 5, 0, 10, 2 * W], [L + 5, 0, 10, 2 * W]], 0.002, 1);
  const lines: [number, number, number, number][] = [];
  for (let x = -L; x <= L; x += 5) lines.push([x, 0, Math.abs(x) === L ? 0.34 : 0.2, 2 * W]);
  for (let x = -L + 1; x < L; x++) if (x % 5) for (const z of [-W + 1.1, -3.1, 3.1, W - 1.1]) lines.push([x, z, 0.13, 0.75]);
  lines.push([0, -W - 0.5, 2 * L + 21, 1], [0, W + 0.5, 2 * L + 21, 1], [-L - 10.25, 0, 0.6, 2 * W + 2], [L + 10.25, 0, 0.6, 2 * W + 2]);
  // Five short yards painted for the race, so a lead in inches can be read off the ground.
  flat(COLOR.paint, lines, 0.004, 2);
  flat(COLOR.paint, [1, 2, 3, 4].map((x) => [x, 16, 0.1, 5]), 0.004, 2).name = "yards";
  for (let c = 10; c <= 90; c += 10) for (const z of [-19.5, 21]) { const d = digits(String(c), 0, 6.4); d.position.set(c - 50, 0.006, z); g.add(d); }
  for (const [text, x, turn] of [["Run", -L - 5, Math.PI / 2], ["Pass", L + 5, -Math.PI / 2]] as const) { const d = digits(text, turn, 9); d.position.set(x, 0.006, 0); g.add(d); }
  return g;
}

export function football(): THREE.Mesh {
  const curve = Array.from({ length: 17 }, (_, i) => { const t = -1 + i / 8; return new THREE.Vector2(0.105 * Math.pow(Math.max(0, 1 - t * t), 0.72), t * 0.19); });
  const m = new THREE.Mesh(new THREE.LatheGeometry(curve, 20), plastic(COLOR.ball));
  m.geometry.rotateZ(Math.PI / 2); m.castShadow = true;
  return m;
}
