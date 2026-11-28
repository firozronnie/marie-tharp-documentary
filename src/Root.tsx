import React from 'react';
import { Composition } from 'remotion';
import { MarieTharpFull } from './MarieTharpFull';

export const RemotionRoot: React.FC = () => {
	return (
		<>
			<Composition
				id="MarieTharpFull"
				component={MarieTharpFull}
				durationInFrames={1620}
				fps={30}
				width={1080}
				height={1920}
			/>
		</>
	);
};
