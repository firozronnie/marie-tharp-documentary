// Marie Tharp documentary — 12 shots, 54 s, 1620 frames, no voice.
// One plate per shot (1152x2048, baked in plates.py). Hard cuts between
// shots; the camera glides slowly inside every shot (see camera.ts).

export interface Shot {
	id: number;
	start: number;
	end: number;
	plate: string;
	story: string;
}

export const SHOTS: Shot[] = [
	{ id: 1, start: 0, end: 119, plate: 'plate-01.jpg', story: 'THE OCEAN FLOOR HAS MOUNTAINS.' },
	{ id: 2, start: 120, end: 239, plate: 'plate-02.jpg', story: 'ONE WOMAN SAW THEM FIRST.' },
	{ id: 3, start: 240, end: 389, plate: 'plate-03.jpg', story: '1952. WOMEN WERE BARRED FROM THE SHIPS.' },
	{ id: 4, start: 390, end: 539, plate: 'plate-04.jpg', story: 'SO SHE MAPPED IT FROM SOUNDINGS.' },
	{ id: 5, start: 540, end: 689, plate: 'plate-05.jpg', story: 'SIX PROFILES. ONE STRANGE VALLEY.' },
	{ id: 6, start: 690, end: 809, plate: 'plate-06.jpg', story: 'A RIFT VALLEY SPLIT THE RIDGE.' },
	{ id: 7, start: 810, end: 959, plate: 'plate-07.jpg', story: '"GIRL TALK," HER BOSS SAID.' },
	{ id: 8, start: 960, end: 1109, plate: 'plate-08.jpg', story: 'THEN THE EARTHQUAKES LINED UP.' },
	{ id: 9, start: 1110, end: 1259, plate: 'plate-09.jpg', story: '1957. THE FIRST MAP OF THE OCEAN FLOOR.' },
	{ id: 10, start: 1260, end: 1409, plate: 'plate-10.jpg', story: '40,000 MILES OF RIDGE. ONE PLANET.' },
	{ id: 11, start: 1410, end: 1529, plate: 'plate-11.jpg', story: 'WHAT SHE PROVED' },
	{ id: 12, start: 1530, end: 1619, plate: 'plate-12.jpg', story: 'MARIE THARP 1920-2006' },
];

export function getShot(frame: number): Shot {
	for (const s of SHOTS) {
		if (frame >= s.start && frame <= s.end) return s;
	}
	return SHOTS[SHOTS.length - 1];
}

export function getPrevShot(frame: number): Shot | null {
	const s = getShot(frame);
	const i = SHOTS.indexOf(s);
	return i > 0 ? SHOTS[i - 1] : null;
}

// Plate y (in 1152x2048 plate px) where the photo area ends — the exact
// bottom of the framed photo in each plate (measured from plates.py:
// photo height + 48). The photo starts at y=48 (top paper margin).
// Shots 1-10 split into two layers: the photo (camera glides over it)
// above, and the story band + evidence card + source credit (static)
// below. Shots 11-12 have no photo area — they render as one static
// full plate. WARNING: these must match plates.py exactly — a value even
// 100px too high makes the lower layer start too low and CLIPS the top
// of the story band (that is what happened to S3/S9 in the first build).
export const PHOTO_BOTTOM: Record<number, number> = {
	1: 1234, // full map 544 + detail 594 (band starts 1220, overlaps 14px)
	2: 1122, // tharp-conversing fit_width 1056 -> 1074 tall
	3: 1134, // kane-ship fit_width 1056 -> 1086 tall
	4: 1130, // heezen-tharp-fathometer fit_width 1056 -> 1082 tall
	5: 1128, // tharp-drafting-table fit_width 1056 -> 1080 tall
	6: 1298, // ridge crop fit_height 1250
	7: 1123, // face crop fit_width 1056 -> 1075 tall
	8: 1310, // seismicity crop fit_width 1056 -> 1262 tall
	9: 1144, // title 351 + strip + full map 544 (600..1144)
	10: 1317, // world-map crop fit_width 1056 -> 1269 tall
};
