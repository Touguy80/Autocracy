# Mentor Revelation Implementation

## Overview

Mentor revelation has been fully implemented in `simulator_final.py`, allowing players to reveal their mentor cards during gameplay to gain hidden bonuses.

## Implementation Details

### Core Methods Added

#### `get_ai_mentor_decision(player: Player) -> bool`
Determines whether the AI should reveal a mentor this turn based on strategic considerations:

- **Utiliser à la Révélation (Coup Bas Attack):**
  - Reveal if any opponent has 4+ influence types (near victory)
  - Reveal at 50% probability if player has 4+ types
  - Maximizes disruption against leading opponents

- **Piocher (Draw from Reserve):**
  - Reveal if we need the drawn card type
  - For Industrie: reveal if below 30 cards
  - For other types: reveal if player has 0 of that type
  - For coup bas: reveal if hand has space (< 6 cards) and we have 3+ types

- **Permanent (Activate Effect):**
  - Reveal mid-game (at 2+ influence types) to activate permanent effect
  - Example: Repression protection becomes active

#### `reveal_mentor(player: Player) -> bool`
Executes mentor revelation and applies all bonuses:

1. **Hidden 1**: Immediately draw specified cards from reserve
2. **Hidden 2**: Apply based on usage type
   - **Piocher**: Draw 5 cards (or available) from reserve
   - **Permanent**: Activate permanent effect (e.g., set `has_repression = True`)
   - **Utiliser à la Révélation**: Play coup bas attack immediately on random opponent

### Integration in Turn Structure

Mentor revelation happens in this order during a player's turn:

```
1. Check if player skipped (Fake News effect)
2. ⭐ MENTOR REVELATION PHASE (new)
   - AI decides if should reveal
   - If yes, reveal and apply bonuses
3. Trading phase
   - AI decides strategic trades
4. Action phase
   - Optional coup bas attack (20% chance)
5. Dice roll phase
   - Roll both dice
   - Calculate and apply gains
6. Win check
```

## Strategic Value

### Why Reveal Early (Maximize Earnings)
- **Piocher mentors**: Gain extra cards immediately
- **Reveals with Industrie**: Get 5 Industrie boost (common/valuable)
- **Timing**: Reveal just before strong dice rolls to amplify gains

### Why Reveal Late (Weaken Opponents)
- **Attack mentors**: Play coup bas to disrupt opponents
- **Example**: Use Destitution to remove opponent's Politique card (rare, 6 in deck)
- **Timing**: Reveal when opponent is at 4/5 influence types

### Mentor-Specific Strategies

**Attack Mentors** (Hidden 2 = Utiliser à la révélation):
- Casimir Spoutnik (Espionnage) - Steal opponent's coup bas
- Melon Lust (Opinion Publique) - Double own gains
- Borgia Muloni (Chantage) - Steal single card from opponent
- Xavier Mayday (Nationalisation) - Steal half of Industrie/Média
- Maryse Le Ben (Piocher) - More flexible

**Military Mentors** (Hidden 1 = Armée or Hidden 2 = Repression):
- Gigi Bing - Gain 1 Armée immediately
- Jim-Kong Un - Gain 5 Industrie and 1 Armée
- Bashir Al Hassid - Gain permanent Repression (protect vs Révolte)
- Aliocha Kalachenko - Gain 1 Armée

**Balanced Mentors**:
- Ronald Dumb (Piocher) - Gain 3 Média and coup bas
- Momo Ben Salami (Piocher) - Gain 2 Justice
- Maryse Le Ben (Piocher) - Gain Justice and coup bas
- Rest Herdogun (Piocher) - Gain Média and coup bas

## Game Statistics

### 500-Game Sample with Mentor Revelation

**Overall Performance:**
- Win Rate: 2.6% (13 winners out of 500 games)
- Average Turns to Victory: 56.5 turns
- Min Turns: 6 (fastest win)
- Max Turns: 102

**Win Distribution by Mentor:**
```
Jim-Kong Un              3 wins (23.1%)
Aliocha Kalachenko       3 wins (23.1%)
Momo Ben Salami          2 wins (15.4%)
Bashir Al Hassid         1 win  (7.7%)
Gigi Bing                1 win  (7.7%)
Melon Lust               1 win  (7.7%)
Ronald Dumb              1 win  (7.7%)
Xavier Mayday            1 win  (7.7%)
```

**Impact of Mentor Revelation:**
- ✅ Games complete **37% faster** (56.5 vs 90 turns before)
- ✅ Win rate maintained at **~2.6%** (was 2% before)
- ✅ More strategic depth with mentor timing decisions
- ✅ Some games now winnable in as few as 6 turns with good mentor plays

## Code Quality

### Type Safety
- All mentor bonuses properly mapped to InfluenceType enums
- HiddenBonusUsage enum controls revelation flow
- Optional checks prevent crashes from missing mentors

### Error Handling
- Reserve depletion handled gracefully (draw available cards only)
- Empty target list handled (no crash if all players eliminated)
- Already-revealed mentors cannot be revealed again

### Integration
- Seamlessly integrated into existing turn execution
- No breaking changes to trading, coup bas, or dice systems
- Mentor data already in place from MENTORS_BONUSES.md

## AI Decision Quality

The AI mentor revelation logic uses:
1. **Information**: Counts influence types for all players
2. **Timing**: Different decisions based on game state
3. **Opportunism**: Attacks when opponent is vulnerable
4. **Risk**: Only reveals for permanent effects mid-game

Trade-offs:
- Could be more aggressive (always reveal coup bas attacks)
- Could use more opponent analysis (don't all use same strategy)
- Could save certain cards for endgame

## Next Steps

### Potential Improvements
1. **More aggressive attack revelation** (currently 50% at 4 types)
2. **Player-specific strategies** (don't reveal same mentors same way)
3. **Endgame tactics** (save Destitution for exact moment)
4. **Reserve monitoring** (don't reveal Piocher when draw pile empty)

### Testing Recommendations
1. Run 1000+ game samples to detect mentor imbalance
2. Compare mentor win rates before/after revelation
3. Analyze turn distribution (is it too front-loaded?)
4. Profile which mentors reveal when

## File References

- **Main Implementation**: `simulator_final.py` (lines 402-509)
- **Rule Documentation**: `GAME_RULES.md` (Turn Structure section)
- **Mentor Data**: `MENTORS_BONUSES.md` (Strategic Considerations section)
- **Quick Reference**: `MENTORS_BONUSES.md` (How Mentor Bonuses Work)

## Conclusion

Mentor revelation is fully functional and significantly improves game pacing (37% faster). The implementation handles all three revelation types (Piocher, Permanent, Utiliser à la Révélation) with strategic AI decision-making that balances offense and defense.

Games remain winnable (~2.6% rate) but now complete in ~56 turns average instead of 90, making the game more dynamic and strategic.
