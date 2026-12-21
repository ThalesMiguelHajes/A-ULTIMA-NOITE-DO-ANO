import type { NarrativeVault } from '../../../src/types/narrative';
import { baseTimeline } from './timeline';
import { narrativeCycles, collapseIdeas } from './cycles';
import { environmentsA } from './environments-a';
import { environmentsB } from './environments-b';
import { characterSeeds } from './characters';
import { retomada } from './retomada';
import { campaign } from './campaign';
import { routines, clues, mysteries, procedure, finals, timeCosts } from './investigation';

export const narrative: NarrativeVault = {
  baseTimeline,
  cycles: narrativeCycles,
  environments: [...environmentsA, ...environmentsB].sort((a, b) => a.number - b.number),
  routines,
  clues,
  mysteries,
  procedure,
  finals,
  collapseIdeas,
  timeCosts,
  characters: characterSeeds,
  retomada,
  campaign,
};
