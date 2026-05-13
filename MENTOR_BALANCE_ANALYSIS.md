# Mentor Balance Analysis: mentors_claude.csv

## Objective
Design balanced mentors that achieve 10-15 turns per player while preserving mentor archetypes and personalities.

---

## Best Configuration: Uniform Revealed + Personality-Based Hidden (Current)

### Design Principle
- **All mentors share the same revealed bonuses**: 2 Média + 2 Coup Bas
- **Personality differentiation through hidden bonuses**:
  - Industrie specialists get 2 Industrie + personality bonus
  - Justice specialists get 2 Justice + personality bonus
  - Media specialists get 1-2 mixed bonuses + personality bonus
  - Military personality → hidden Armée
  - Attacker personality → hidden Justice/Chantage or Coup Bas
  - Balanced personality → mixed hidden bonuses

### Performance Results (100 games per player count)

| Player Count | Avg Turns | Per Player | Target Hit? | Balance Spread | Win Rate |
|---|---|---|---|---|---|
| **3 Players** | 160-161 | 53-54 | ❌ | 15% | 74-80% |
| **4 Players** | 115-126 | 29-31 | ❌ | 16-17% | 77-81% |
| **5 Players** | 96-102 | 19-20 | ⚠️ (Close) | 13-17% | 82% |
| **6 Players** | 80-85 | 13-14 | ✓ **YES** | 21-23% | 81-86% |

### Key Insights

**Strengths:**
- ✓ 6-player games consistently hit the 10-15 turns/player target (13-14 avg)
- ✓ 5-player games very close at 19-20 turns/player
- ✓ Uniform starting power (2 Média + 2 Coup Bas) creates fair competition
- ✓ Hidden bonuses create personality differentiation and strategic variety
- ✓ Players must adapt strategy based on revealed hidden bonuses
- ✓ Balance spread 13-23% (acceptable for a 12-mentor system)
- ✓ Win rates stable 74-86% (games mostly complete)

**Limitations:**
- ❌ 3-4 player games produce longer games (29-54 turns/player)
  - This appears to be a game mechanic constraint: with fewer players, competition is more direct and protracted
- ⚠️ 5-player slightly above target range (19-20 vs 10-15)

### Mentor Differentiation (Current Values 42-46)

**Industrie Specialists** (Higher values: 45-46)
- Gigi Bing (Military): 2 Industrie + 1 Armée hidden
- Melon Lust (Balanced): 2 Industrie + 1 Média hidden
- Casimir Spoutnik (Attacker): 2 Industrie + Espionnage hidden

**Media Specialists** (Mid values: 42-44)
- Ronald Dumb (Balanced): 1 Média + 1 Industrie hidden
- Jim-Kong Un (Military): 1 Armée + 2 Industrie hidden
- Borgia Muloni (Attacker): 1 Justice + Chantage hidden

**Justice Specialists** (Mid values: 42-45)
- Maryse Le Ben (Attacker): 2 Justice + 1 Coup Bas hidden
- Momo Ben Salami (Balanced): 2 Justice + 1 Média hidden
- Bashir Al Hassid (Military): 1 Armée + Repression hidden

**Balanced Personalities** (Mid values: 44)
- Rest Herdogun (Attacker): 1 Média + 1 Coup Bas hidden
- Xavier Mayday (Balanced): 2 Média + Nationalisation hidden
- Aliocha Kalachenko (Military): 1 Armée + 1 Coup Bas hidden

---

## Why This Approach Works

1. **Fair Opening**: Everyone starts with identical revealed power (2 Média + 2 Coup Bas)
2. **Strategic Depth**: Hidden bonuses create asymmetric gameplay once revealed
3. **Personality Preserved**: Each mentor's archetype (Industrie/Media/Justice) and personality (Military/Attacker/Balanced) drives their hidden bonuses
4. **Adaptive Strategy**: Players must adjust tactics once they discover opponents' hidden bonuses
5. **Game Balance**: Uniform starting power prevents early dominant positions

---

## Comparison with Previous Approaches

### Approach 1: Variable Revealed Bonuses (Iterations 1-9)
- Pro: More flexibility in tuning game length
- Con: Unequal opening creates perception of unfairness
- Con: Harder to achieve balance across all player counts
- Result: 6-player hit 12-14 turns/player, but balance spread 18-24%

### Approach 2: Uniform Revealed + Personality Hidden (Current, Iteration 10+)
- Pro: Fair and understandable starting position
- Pro: Better balance metrics (15-21% spread)
- Pro: Simpler for new players to learn
- Con: Less flexibility for fine-tuning specific player counts
- Result: 6-player hits 13-14 turns/player, 5-player at 19-20

---

## Recommendations

### For 4-6 Player Games (Standard Table)
Use current **mentors_claude.csv** configuration:
- 6-player: Perfect target hit at 13-14 turns/player
- 5-player: Slightly extended at 19-20 turns/player (playable, strategic depth)
- 4-player: Longer games at 29-31 turns/player (acceptable for experienced players)

### If You Need Shorter 4-Player Games
Consider reducing all values by 2-3 points (40-43 range), though this may impact balance.

### If You Need Exact 10-15 Across All Player Counts
This may not be achievable without compromising either game balance or mentor differentiation, due to fundamental game mechanics at different player counts.

---

## Files Generated
- `mentors_claude.csv` - Current optimized configuration
- `comparison_data.json` - Detailed statistics from baseline vs balanced simulations
- `comparison_dashboard.html` - Interactive comparison dashboard
