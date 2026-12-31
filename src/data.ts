// Lumnek Bay is a fictional resort.
// Building, layout, units, rates and availability are invented for illustration.
export const RENDERS = `${import.meta.env.BASE_URL}media`;
export const FLOORS = 12;
export const FRAMES = 36;

export interface Unit { id: string; floor: number; n: number; type: string; size: number; rate: number; open: boolean }

export const units: Unit[] = Array.from({ length: FLOORS * 4 }, (_, i) => {
  const floor = Math.floor(i / 4) + 1;
  const n = (i % 4) + 1; // 1 and 2 at the back, 3 and 4 facing the front
  const big = n > 2;
  return {
    id: `${floor * 100 + n}`, floor, n,
    type: big ? 'One-bedroom' : 'Studio',
    size: big ? 74 : 48,
    rate: (big ? 6200 : 3800) + (floor - 1) * 150,
    open: (i * 7) % 5 > 1,
  };
});

// yaw is the opening direction in radians (0 faces the sea).
// Hotspots are positions in the 360 image: u across (0 to 1), v down (0 to 1).
export const roomTabs = [
  { id: 'bed', name: 'Bedroom', yaw: -0.62, spots: [{ label: 'King bed', u: 0.345, v: 0.585 }, { label: 'Sea-facing glass', u: 0.545, v: 0.46 }, { label: 'Reading corner', u: 0.645, v: 0.58 }] },
  { id: 'living', name: 'Living & dining', yaw: -0.85, spots: [{ label: 'Lounge', u: 0.2, v: 0.68 }, { label: 'Marble coffee table', u: 0.36, v: 0.645 }, { label: 'Dining for four', u: 0.64, v: 0.585 }] },
  { id: 'bath', name: 'Bath', yaw: -0.4, spots: [{ label: 'Freestanding tub', u: 0.4, v: 0.605 }, { label: 'Twin vanity', u: 0.71, v: 0.555 }] },
  { id: 'deck', name: 'Balcony', yaw: -0.3, spots: [{ label: 'Sun loungers', u: 0.385, v: 0.63 }, { label: 'Outdoor sofa', u: 0.7, v: 0.6 }] },
];
