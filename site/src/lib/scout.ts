/** The scout's table, one value per doubling of the odds: even, 2 to 1, 4 to 1, 8 to 1. It stops growing at 8 to 1. */
export const PER_DOUBLING = 0.12, COMBINE_PER_DOUBLING = 0.11, MOST = 3;
export const doublings = (chance: number) => Math.min(MOST, Math.max(0, Math.log2(chance / (100 - chance))));
export const takeOff = (chance: number) => PER_DOUBLING * doublings(chance);
export const combine = (chance: number) => COMBINE_PER_DOUBLING * doublings(chance);
