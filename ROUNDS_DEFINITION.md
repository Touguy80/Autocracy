# Turn vs Round Definition

## Definitions

### Turn (Individual Player Action)
- **One player completes their full action sequence:**
  1. Mentor revelation phase
  2. Trading phase
  3. Win condition check
  4. Optional attack (20% chance)
  5. Dice roll phase
  6. Apply gains
  7. Post-gains attacks (Détournement, Droits de Douane)

- **In simulator code:** Each call to `execute_turn(player)`
- **Timing:** Happens once per player per rotation

### Round (Complete Game Cycle)
- **All players have acted once**
- **Calculation:** `Rounds = Total Turns / Number of Players`
- **Example:** 
  - 3-player game with 66.8 turns = 66.8 ÷ 3 = 22.3 rounds
  - 4-player game with 80.3 turns = 80.3 ÷ 4 = 20.1 rounds

---

## Metric Conversion

### Before (Using Turns - Individual Player Actions)
| Player Count | Total Turns | Interpretation |
|---|---|---|
| 3P | 66.8 | 66.8 individual player actions |
| 4P | 80.3 | 80.3 individual player actions |
| 5P | 92.5 | 92.5 individual player actions |
| 6P | 108.8 | 108.8 individual player actions |

### After (Using Rounds - Complete Cycles)
| Player Count | Total Rounds | Min | Max | Median |
|---|---|---|---|---|
| 3P | 22.3 | 5.0 | 122.3 | 20.0 |
| 4P | 20.1 | 3.8 | 79.0 | 19.0 |
| 5P | 18.5 | 2.6 | 62.2 | 17.2 |
| 6P | 18.1 | 3.0 | 63.5 | 16.7 |

---

## Key Insight: Inverse Scaling

**Surprising finding:** Games get SHORTER with more players!

```
3-player:  22.3 rounds
4-player:  20.1 rounds  (-2.2 rounds, -9.9%)
5-player:  18.5 rounds  (-1.6 rounds, -8.0%)
6-player:  18.1 rounds  (-0.4 rounds, -2.2%)

Total speedup: 3P → 6P is 18.6% faster
```

### Why?
- More players = more opportunities for someone to win
- More players = more trading activity
- More players = more mentor bonuses (more revelations)
- Higher probability of reaching win condition earlier

### Game Flow Analogy
- **3P:** Each player acts less frequently (1 in 3 players per turn)
  - More waiting = slower game progression
  
- **6P:** Each player acts less frequently (1 in 6 players per turn)
  - BUT 6 chances per round for someone to win
  - Faster overall completion despite more total turns

---

## Impact on Game Design

### Strategic Implications
1. **Game length predictable:** 18-22 rounds regardless of player count
2. **Fairness improved:** More players = equal playing time
3. **Engagement:** No player dominates due to turn frequency
4. **Scalability:** Game works well at any player count

### Why Rounds > Turns for Analysis
- **Turns:** Confusing (which player? which round?)
- **Rounds:** Clear (everyone acts once = 1 round)
- **Comparable:** Easy to compare across different player counts
- **Intuitive:** Matches common board game terminology

---

## Dashboard Updates

### General Dashboard
- ✅ Changed "Average Game Length" from 87.1 turns → 19.7 rounds
- ✅ Updated game length chart to show 22.3, 20.1, 18.5, 18.1 rounds
- ✅ Clarified all metrics use rounds

### Detailed Dashboard  
- ✅ Updated each player count stats to show rounds
- ✅ Changed "Avg Game Length" to "Avg Game Rounds"
- ✅ Adjusted accompanying metrics accordingly

### Documentation
- ✅ DASHBOARD_GUIDE.md updated with new metrics
- ✅ All references to "turns" replaced with "rounds"
- ✅ Key insight about inverse scaling documented

---

## Examples

### 3-Player Game with 66.8 Individual Turns
```
Round 1: Player 1 acts → Player 2 acts → Player 3 acts
Round 2: Player 1 acts → Player 2 acts → Player 3 acts
Round 3: Player 1 acts → Player 2 acts → Player 3 acts
...
Round 22.3: Player 1 acts → WINNER!

Total: 22.3 complete rounds = 66.8 total player actions
```

### 6-Player Game with 108.8 Individual Turns
```
Round 1: Players 1-6 each act once (6 turns total)
Round 2: Players 1-6 each act once (6 turns total)
...
Round 18.1: Players 1-6 each act once (6 turns total)

Total: 18.1 complete rounds = 108.8 total player actions
```

---

## Summary

| Aspect | Turn | Round |
|--------|------|-------|
| **Definition** | Individual player action | All players act once |
| **Count in 3P game** | 66.8 | 22.3 |
| **Count in 6P game** | 108.8 | 18.1 |
| **Usage** | Implementation details | Game balance analysis |
| **Comparison** | Harder to compare | Easy to compare |
| **Intuitive** | Less clear | More clear |

**Conclusion:** Rounds are the better metric for analyzing game balance and progression.
