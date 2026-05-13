# Autocracy Board Game - Project Files

This folder contains the complete Autocracy board game implementation, including game rules, reference materials, mentor bonuses, and a simulation engine.

## Reference Documents

All reference documents are organized by topic for easy lookup:

### Core Game Rules
- **[GAME_RULES.md](GAME_RULES.md)** - Complete ruleset with objectives, setup, turn structure, and trading mechanics
- **[MENTORS_BONUSES.md](MENTORS_BONUSES.md)** - All 12 mentors with their revealed and hidden bonuses

### Game Components
- **[DICE_CONFIGURATION.md](DICE_CONFIGURATION.md)** - Face distributions for both 12-sided dice with strategic analysis
- **[COUP_BAS_CARDS.md](COUP_BAS_CARDS.md)** - All 12 dirty trick cards with effects and play mechanics
- **[INFLUENCE_CARDS.md](INFLUENCE_CARDS.md)** - Influence card quantities and trading hierarchy
- **[MENTOR_BONUS_MECHANICS.md](MENTOR_BONUS_MECHANICS.md)** - Deep dive into mentor revelation mechanics and strategies

### Data Files
- **[mentors.csv](mentors.csv)** - Mentor data in tabular format (source for markdown files)

## Simulation Engine

### Running the Simulator
```bash
cd /Users/guy/Documents/Claude/Projects/Autocracy
python3 -u simulator_final.py
```

The simulator implements:
- ✅ Game initialization with mentor distribution (12 mentors)
- ✅ Dice rolling mechanics (both 12-face dice with correct distributions)
- ✅ Influence calculation and gain system
- ✅ Reserve management (influence cards with finite quantities)
- ✅ Trading system with exchange rates and validation
- ✅ Coup Bas card deck (36 cards, 12 types with variable quantities)
- ✅ All 12 coup bas effects (Nationalisation, Révolte, Espionnage, etc.)
- ✅ 3 defensive mechanics (Fake News Defense, Corruption Redirect, Chantage Defense)
- ✅ Mentor revelation system with 3 Hidden 2 usage types
- ✅ Single die option for strategic play
- ✅ Win condition checking (at correct turn timing)
- ✅ Detailed game logging (mentor reveals, trades, attacks, coup bas gains)
- ✅ Multi-game statistics and analysis (1000 games per player count)

### Simulator Output
The simulator runs 1000 games per player count (3, 4, 5, 6 players) and generates:
- Game logs in `game_logs/{playercount}players/game_####.json`
- Statistics: win rates, average turns, mentor performance
- Attack distribution and defense effectiveness
- Mentor revelation timing analysis
- Coup bas earning and playing patterns

## Project Organization

### Document Quality
All reference documents are:
- ✅ **Complete** - All rules from Notion pages consolidated
- ✅ **Searchable** - Organized by topic with clear structure
- ✅ **Linked** - Cross-references between related documents
- ✅ **Formatted** - Tables, examples, and callouts for clarity

### Code Quality
- ✅ **Extensible** - Clean class structure for easy additions
- ✅ **Documented** - Docstrings and comments throughout
- ✅ **Testable** - Runs standalone with built-in statistics
- ✅ **Modular** - Easy to add trading and attack mechanics

## Quick Reference

### Win Condition
**Own at least 1 card of each influence type** (Industrie, Média, Justice, Armée, Politique).

**Timing:** Win condition is checked at the start of your turn, AFTER mentor revelation and trading phase, but BEFORE rolling dice. You can execute exchanges/trades to reach the win condition on your turn. If you have 1 of each type at this point, you immediately win and the game ends.

### Exchange Rates
- 5 Industrie ↔ 1 Média
- 2 Média ↔ 1 Justice
- 2 Justice ↔ 1 Armée
- 2 Armées ↔ 1 Politique

### Influence Deck
- Industrie: 60 cards (50%)
- Média: 24 cards (20%)
- Justice: 18 cards (15%)
- Armée: 12 cards (10%)
- Politique: 6 cards (5%)

### Coup Bas Hand Limit
Maximum 6 Coup Bas cards. Excess remain in reserve.

## Simulator Status

✅ **FULLY FUNCTIONAL AND TESTED (as of May 12, 2026)**

**Completion Status:**
- 100% game completion rate across all player counts (3-6 players)
- 0 timeouts (previously 17-20%)
- All bugs fixed and validated

**Latest Test Results (1000 games per player count):**
- 3-player: 100% win rate, 23.5 avg turns
- 4-player: 100% win rate, 20.7 avg turns  
- 5-player: 100% win rate, 19.0 avg turns
- 6-player: 100% win rate, 18.6 avg turns

**Mentor Balance:** Good (7.9-13.0% spread)

**See:** `TIMEOUT_FIX_SUMMARY.md` for details on critical bugs fixed

## Files to Archive/Delete

Consider archiving these debug/analysis files:
- `test_*.py` - Old test files
- `debug_*.py` - Debug scripts
- `diagnose_*.py` - Diagnostic scripts
- `*_ANALYSIS.md` - Old analysis documents
- `*_DISCUSSION.md` - Old discussion docs
- `*VALIDATION*.md` - Old validation guides
- `*SUMMARY*.md` - Old summary docs
- `*STATUS*.md` - Old status docs

These have been superseded by the clean reference documents.
