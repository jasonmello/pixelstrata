# Balancing economy, progression and difficulty

Use this once the core loop is fun: in Production, when a system adds a currency, drop rate, upgrade
or difficulty step, and in Polish, before a playtest. In a prototype, tune by hand instead. If a
genre skill has its own numbers (`tower-defense`, `roblox-simulator-economy`), start from those and
use this guide to check them.

Simulation finds numbers that cannot work. It does not tell you what feels good: confirm every
change by playing.

## 1. List what moves

Write these in `docs/gdd.md` before changing a number:

- **Faucets:** everything that gives currency, with amount and times per hour.
- **Sinks:** everything that takes it away (repairs, consumables, fees).
- **Goals:** what the player saves for, in order, with costs.
- **Links:** what else changes when this number changes (damage → fight length → potions → gold).

Take the values from the game's data files or code. Mark a guessed value as a guess.

## 2. Model three players

| Profile | Plays | Income compared with average |
|---------|-------|------------------------------|
| casual | short sessions, main path only | lower |
| average | main path and some side content | 1.0 |
| dedicated | long sessions, best routes | higher |

Balance for the average player, then check that the casual one still reaches the goals and the
dedicated one still has something to buy. Replace the guesses with playtest data when you have it.

## 3. Simulate

`<skill-dir>/scripts/balance_sim.py` needs only Python 3. The same `--seed` repeats the same result.

```bash
python3 <skill-dir>/scripts/balance_sim.py economy economy.json                       # hours to each goal
python3 <skill-dir>/scripts/balance_sim.py economy economy.json --sensitivity quests  # same, at -20% to +20%
python3 <skill-dir>/scripts/balance_sim.py drop --chance 0.02 --pity 80 --per-hour 12 # attempts to get a drop
python3 <skill-dir>/scripts/balance_sim.py choice 0.70:10 0.25:0 0.05:-5 --times 20   # value of a gamble
```

`economy.json`:

```json
{
  "hours": 40,
  "profiles": { "average": { "hours_per_day": 1.5, "income": 1.0 } },
  "faucets": [
    { "name": "quests", "amount": 100, "per_hour": 3 },
    { "name": "rare chest", "amount": 400, "per_hour": 4, "chance": 0.05 }
  ],
  "sinks": [{ "name": "potions", "amount": 25, "per_hour": 4 }],
  "goals": [{ "name": "iron sword", "cost": 400 }]
}
```

- `hours` is total play time. `income` multiplies faucets only.
- `chance` is optional (default 1) and applies to each event.
- Players buy goals in the listed order, as soon as they can pay. A sink never takes the wallet
  below zero.
- One currency per file. The model leaves out player skill, trading and choosing what to buy.

## 4. Read the result

| You see | It means | Try |
|---------|----------|-----|
| `never` for the casual player | the goal is out of reach in the planned hours | cheaper goal, or a faucet on the main path |
| a `wait` much longer than the ones before it | a stretch with nothing to earn | a smaller goal in between |
| a lot unspent after the last goal | currency loses its value | another goal or an optional sink |
| often cannot pay a sink | the player feels poor | lower the sink |
| unlucky 5% far behind the median | luck decides more than play | a guaranteed drop (`--pity`), or smaller and more frequent rewards |
| a big jump from a 10% change | the system depends too much on that number | change the structure, not the number |

Look at the unlucky 5%, not only the average: those players also judge the game.

## 5. Check choices and difficulty

- **Choices:** no option should win in every situation. A riskier option needs a higher expected
  value than the safe one, or nobody has a reason to take it.
- **Difficulty:** compare fight length and damage taken along the game. Alternate hard and easy
  stretches. Higher difficulty should change enemy behaviour or numbers of enemies, not only health.
- **Real money:** show the odds of any paid random reward, and check store and local law first.

## 6. Change and record

1. Change one number at a time and run the simulation again.
2. Run the game and play the affected part.
3. Add a line to `docs/devlog.md`: old value, new value, why, and what the playtest showed.

Adapted in part from `game-balance-check` in
[AlterLab GameForge](https://github.com/AlterLab-IEU/AlterLab_GameForge) (MIT).
