// Marie Tharp documentary camera — pure 2D pan/zoom.
// The transform math is the speed-camera-2d one (verified): the visible
// window's top-left corner is
//   tx = -((cx+1)/2) * (W - VW/s) * s,  ty = -((cy+1)/2) * (H - VH/s) * s
// where s = 0.9375*z. So cx=-1 shows the region's left edge, cx=+1 its
// right edge, cx=0 centred; cy=-1 top, cy=+1 bottom. tx/ty are in
// VIEWPORT px (CSS translate adds after the scale).

export interface Keyframe {
	frame: number;
	zoom: number;
	cx: number;
	cy: number;
}

export interface CamState {
	zoom: number;
	cx: number;
	cy: number;
}

// Keyframes are tuned for the PHOTO region of each plate (see shots.ts
// PHOTO_BOTTOM), not the whole plate: the story band + card + source
// stay static below the photo, so the camera only glides over the photo.
//
// GENTLE push-ins only (zoom 1.05 -> 1.12): the labels sit at the very
// top of every photo, so a big pan-down would slice them in half. cy
// stays <= -0.6 (upper region) on every labelled shot so the label
// survives the whole shot; the zoom does the moving. Only S7 (no label)
// and S9 (the title IS the content, cy=-1 pins its top edge) move more.
export const CAMERA_KEYFRAMES: Keyframe[] = [
	// S1: gentle push-in on the map, label stays in frame
	{ frame: 0, zoom: 1.05, cx: 0, cy: -0.6 },
	{ frame: 119, zoom: 1.12, cx: 0, cy: -0.6 },
	// S2: gentle push-in, face left, label top-right stays in frame
	{ frame: 120, zoom: 1.05, cx: -0.3, cy: -0.6 },
	{ frame: 239, zoom: 1.12, cx: -0.3, cy: -0.6 },
	// S3: gentle push-in on the deck (label is far left, cx pans left)
	{ frame: 240, zoom: 1.05, cx: -0.7, cy: -0.6 },
	{ frame: 389, zoom: 1.12, cx: -0.6, cy: -0.6 },
	// S4: gentle push-in on the record strip
	{ frame: 390, zoom: 1.05, cx: -0.15, cy: -0.6 },
	{ frame: 539, zoom: 1.12, cx: -0.15, cy: -0.6 },
	// S5: gentle push-in (label far left, maps right — wide window holds both)
	{ frame: 540, zoom: 1.05, cx: -0.7, cy: -0.6 },
	{ frame: 689, zoom: 1.12, cx: -0.7, cy: -0.6 },
	// S6: gentle zoom on the ridge
	{ frame: 690, zoom: 1.05, cx: 0, cy: -0.6 },
	{ frame: 809, zoom: 1.12, cx: 0, cy: -0.6 },
	// S7: no label — push-in on her face, may pan down
	{ frame: 810, zoom: 1.05, cx: -0.1, cy: -0.3 },
	{ frame: 959, zoom: 1.25, cx: -0.15, cy: 0.1 },
	// S8: gentle push-in (label spans the top, cx pans left to hold it)
	{ frame: 960, zoom: 1.05, cx: -0.4, cy: -0.6 },
	{ frame: 1109, zoom: 1.12, cx: -0.35, cy: -0.6 },
	// S9: push-in on the title block, cy=-1 pins the title's top edge
	{ frame: 1110, zoom: 1.1, cx: 0, cy: -1.0 },
	{ frame: 1259, zoom: 1.35, cx: 0, cy: -1.0 },
	// S10: pull-out across the globe
	{ frame: 1260, zoom: 1.12, cx: 0, cy: -0.6 },
	{ frame: 1409, zoom: 1.05, cx: 0, cy: -0.6 },
	// S11/S12: static full plates
	{ frame: 1410, zoom: 1.0, cx: 0, cy: 0 },
	{ frame: 1619, zoom: 1.0, cx: 0, cy: 0 },
];

function lerp(a: number, b: number, t: number): number {
	return a + (b - a) * t;
}

export function sampleCamera(frame: number): CamState {
	const kf = CAMERA_KEYFRAMES;
	if (frame <= kf[0].frame) {
		return { zoom: kf[0].zoom, cx: kf[0].cx, cy: kf[0].cy };
	}
	for (let i = 1; i < kf.length; i++) {
		if (frame <= kf[i].frame) {
			const p = kf[i - 1];
			const n = kf[i];
			const span = n.frame - p.frame;
			let t = span === 0 ? 0 : (frame - p.frame) / span;
			t = t * t * (3 - 2 * t); // smoothstep
			return {
				zoom: lerp(p.zoom, n.zoom, t),
				cx: lerp(p.cx, n.cx, t),
				cy: lerp(p.cy, n.cy, t),
			};
		}
	}
	const last = kf[kf.length - 1];
	return { zoom: last.zoom, cx: last.cx, cy: last.cy };
}

// CSS transform for a W x H (plate px) layer inside a VW x VH viewport
// window. The layer is placed at (0,0) of the window; the transform pans
// and zooms it. Returns a translate (viewport px) + scale string.
export function layerTransform(cam: CamState, w: number, h: number, vw: number, vh: number): string {
	const s = 0.9375 * cam.zoom;
	const maxTx = Math.max(0, w - vw / s);
	const maxTy = Math.max(0, h - vh / s);
	const tx = -((cam.cx + 1) / 2) * maxTx * s;
	const ty = -((cam.cy + 1) / 2) * maxTy * s;
	return `translate(${tx}px, ${ty}px) scale(${s})`;
}
