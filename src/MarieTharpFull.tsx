import React from 'react';
import { AbsoluteFill, Img, staticFile, useCurrentFrame } from 'remotion';
import { getPrevShot, getShot, PHOTO_BOTTOM, Shot } from './scene/shots';
import { layerTransform, sampleCamera, CamState } from './scene/camera';

// The plate's top paper margin is 48 plate px = 45 viewport px.
const TOP_MARGIN = 45;

// Verdict card (shot 11): the check lines stagger in over the baked plate.
// Shot 11 is a static full plate (scale 0.9375), so plate y -> viewport y
// is exactly x0.9375.
const VERDICT_LINES: { text: string; y: number; size: number; sub?: boolean }[] = [
	{ text: 'The seafloor spreads', y: 450, size: 58 },
	{ text: 'Continents move', y: 600, size: 58 },
	{ text: 'Plate tectonics is real', y: 750, size: 58 },
	{ text: "Hubbard Medal, 1978 — National Geographic", y: 900, size: 38, sub: true },
];

const VERDICT_START = 1410;
const VERDICT_STEP = 28;
const VERDICT_FADE = 8;

const ShotLayer: React.FC<{ shot: Shot; cam: CamState }> = ({ shot, cam }) => {
	const src = staticFile(`plates/${shot.plate}`);
	const pb = PHOTO_BOTTOM[shot.id];

	// Shots 11-12: one static full plate.
	if (pb === undefined) {
		return (
			<div
				style={{
					position: 'absolute',
					left: 0,
					top: 0,
					width: 1152,
					height: 2048,
					transform: 'scale(0.9375)',
					transformOrigin: '0 0',
				}}
			>
				<Img src={src} style={{ width: 1152, height: 2048 }} />
			</div>
		);
	}

	// Shots 1-10: photo layer (camera glides) + lower layer (static).
	const photoH = pb - 48; // plate px of photo area
	const photoHvp = photoH * 0.9375; // viewport px
	const lowerHvp = (2000 - photoH) * 0.9375; // plate y (48+photoH)..2048
	const lowerOffset = (48 + photoH) * 0.9375; // viewport px the lower layer is shifted up by

	return (
		<>
			<div
				style={{
					position: 'absolute',
					left: 0,
					top: TOP_MARGIN,
					width: 1080,
					height: photoHvp,
					overflow: 'hidden',
				}}
			>
				<div
					style={{
						position: 'absolute',
						left: 0,
						top: 0,
						width: 1152,
						height: photoH,
						overflow: 'hidden',
						transform: layerTransform(cam, 1152, photoH, 1080, photoHvp),
						transformOrigin: '0 0',
					}}
				>
					<Img src={src} style={{ width: 1152, height: 2048, marginTop: -48 }} />
				</div>
			</div>
			<div
				style={{
					position: 'absolute',
					left: 0,
					top: TOP_MARGIN + photoHvp,
					width: 1080,
					height: lowerHvp,
					overflow: 'hidden',
				}}
			>
				<div
					style={{
						position: 'absolute',
						left: 0,
						top: 0,
						width: 1152,
						height: 2048,
						transform: `translate(0px, ${-lowerOffset}px) scale(0.9375)`,
						transformOrigin: '0 0',
					}}
				>
					<Img src={src} style={{ width: 1152, height: 2048 }} />
				</div>
			</div>
		</>
	);
};

export const MarieTharpFull: React.FC = () => {
	const frame = useCurrentFrame();
	const shot = getShot(frame);
	const prev = getPrevShot(frame);
	const cam = sampleCamera(frame);

	const intoShot = frame - shot.start;
	const fade = intoShot < 6 && prev !== null ? intoShot / 6 : 1;

	return (
		<AbsoluteFill style={{ backgroundColor: '#F5F1E6', overflow: 'hidden' }}>
			{prev !== null && intoShot < 6 && (
				<div style={{ position: 'absolute', left: 0, top: 0, width: 1080, height: 1920, opacity: 1 - fade }}>
					<ShotLayer shot={prev} cam={sampleCamera(prev.end)} />
				</div>
			)}
			<div style={{ position: 'absolute', left: 0, top: 0, width: 1080, height: 1920, opacity: fade }}>
				<ShotLayer shot={shot} cam={cam} />
			</div>

			{shot.id === 11 &&
				VERDICT_LINES.map((line, i) => {
					const at = VERDICT_START + 12 + i * VERDICT_STEP;
					const op = Math.min(1, Math.max(0, (frame - at) / VERDICT_FADE));
					if (op <= 0) return null;
					return (
						<div
							key={i}
							style={{
								position: 'absolute',
								left: 0,
								top: line.y,
								width: 1080,
								textAlign: 'center',
								opacity: op,
								fontFamily: 'DejaVu Sans, sans-serif',
								fontSize: line.size,
								fontWeight: line.sub ? 700 : 900,
								color: '#1B2A4A',
							}}
						>
							<span style={{ color: '#2E9E44' }}>{line.sub ? '' : '✓ '}</span>
							{line.text}
						</div>
					);
				})}
		</AbsoluteFill>
	);
};
