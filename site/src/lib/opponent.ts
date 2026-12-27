import file from "../data/opponents.json";

type Week = [week: number, snaps: number, passes: number, expected: number];
interface Team { weeks: [week: number, foe: string, away: number][]; looks: Record<string, Week[]> }
export interface Look { key: string; n: number; passes: number; others: number; habit: number; plan: number; then: Week }
export interface Sheet { off: string; week: number; foe: string; away: boolean; looks: Look[] }

const SHOW = 6, THIN = 30;
const { doubt: DOUBT, least: LEAST, clear } = file;
const TEAMS = file.teams as unknown as Record<string, Team>;
export const CLEAR = clear, proof = file.proof, season = file.season;

export const NAMES: Record<string, string> = { ARI: "Arizona", ATL: "Atlanta", BAL: "Baltimore", BUF: "Buffalo", CAR: "Carolina", CHI: "Chicago", CIN: "Cincinnati", CLE: "Cleveland", DAL: "Dallas", DEN: "Denver", DET: "Detroit", GB: "Green Bay", HOU: "Houston", IND: "Indianapolis", JAX: "Jacksonville", KC: "Kansas City", LAC: "The Chargers", LAR: "The Rams", LV: "Las Vegas", MIA: "Miami", MIN: "Minnesota", NE: "New England", NO: "New Orleans", NYG: "The Giants", NYJ: "The Jets", PHI: "Philadelphia", PIT: "Pittsburgh", SEA: "Seattle", SF: "San Francisco", TB: "Tampa Bay", TEN: "Tennessee", WAS: "Washington" };
const plural = (off: string) => NAMES[off].startsWith("The ");
export const inside = (off: string) => NAMES[off].replace(/^The /, "the ");
export const pct = (v: number) => `${Math.round(100 * v)}%`;
export const weeksOf = (off: string) => TEAMS[off].weeks.map((w) => w[0]);

export function spot(key: string): { down: string; from: string } {
  const [d, togo, form] = key.split("|");
  const nth = ["", "1st", "2nd", "3rd", "4th"][+d], far = togo !== "10+" ? togo : d === "1" ? "10" : "10 or more";
  return { down: `${nth} and ${far}`, from: form === "empty" ? "an empty backfield" : form };
}

/** The page a staff could have printed before this game: only weeks before it count. */
export function sheet(off: string, week: number): Sheet {
  const team = TEAMS[off], game = team.weeks.find((w) => w[0] === week) ?? team.weeks[team.weeks.length - 1];
  const looks = Object.entries(team.looks).map(([key, by]): Look => {
    const past = by.filter((w) => w[0] < game[0]);
    const n = past.reduce((s, w) => s + w[1], 0), passes = past.reduce((s, w) => s + w[2], 0), sum = past.reduce((s, w) => s + w[3], 0);
    const others = sum / n, habit = (passes - sum) / (n + DOUBT);
    return { key, n, passes, others, habit, plan: others + habit, then: by.find((w) => w[0] === game[0]) ?? [game[0], 0, 0, 0] };
  }).filter((l) => l.n >= LEAST).sort((a, b) => Number(a.n < THIN) - Number(b.n < THIN) || Math.abs(b.habit) - Math.abs(a.habit));
  return { off, week: game[0], foe: game[1], away: !!game[2], looks: looks.slice(0, SHOW) };
}

export function headline(off: string, look: Look): string {
  const { down, from } = spot(look.key), many = plural(off);
  if (Math.abs(look.habit) < CLEAR) return `${NAMES[off]} ${many ? "call" : "calls"} it like everyone else on ${down} from ${from}`;
  const verb = look.habit < 0 ? (many ? "run" : "runs") : many ? "pass" : "passes";
  return `${NAMES[off]} ${verb} more than others on ${down} from ${from}`;
}

export function planLine(look: Look): string {
  if (Math.abs(look.habit) < CLEAR) return `Plan for a pass ${pct(look.plan)} of the time. Others: ${pct(look.others)}. No clear habit here.`;
  return `Plan for a pass ${pct(look.plan)} of the time, not ${pct(look.others)}. That rests on ${look.n} snaps${look.n < THIN ? ", so hold it loosely" : ""}.`;
}

/** What they then called on this look, beside what the page and the situation alone had said. */
export function truth(look: Look, week: number): string {
  const [, n, got, rest] = look.then;
  if (!n) return `They did not use this look in week ${week}.`;
  const said = rest + n * look.habit, near = Math.abs(got - rest) - Math.abs(got - said);
  const called = `They called ${got} ${got === 1 ? "pass" : "passes"} in ${n}.`;
  if (Math.abs(look.habit) < CLEAR || Math.abs(near) < 0.05) return `${called} The page and the situation alone were about as close.`;
  return `${called} The page said ${said.toFixed(1)}, the situation alone ${rest.toFixed(1)}. ${near > 0 ? "The page was closer." : "The situation alone was closer this time."}`;
}
