# Autocracy Project Cleanup Guide

## New Clean Reference Files (KEEP)
✅ These are the new, consolidated reference documents:

- **GAME_RULES.md** (4.4K) - Complete rules consolidation
- **MENTORS_BONUSES.md** (2.7K) - Mentor data and mechanics
- **DICE_CONFIGURATION.md** (1.4K) - Dice face distributions
- **COUP_BAS_CARDS.md** (4.2K) - Dirty tricks card reference
- **INFLUENCE_CARDS.md** (2.3K) - Card quantities and hierarchy
- **MENTOR_BONUS_MECHANICS.md** (5.3K) - Mentor revelation strategies
- **README.md** (3.8K) - Project overview and quick reference
- **simulator.py** (17K) - Main simulation engine
- **mentors.csv** (1.2K) - Source data

## Old Debug/Analysis Files (DELETE CANDIDATES)

### Analysis Documents (superseded by reference files)
- ANALYSIS_2000_GAMES.md (11K)
- ANALYSIS_200_GAMES.md (8.5K)
- COUP_BAS_IMPACT_ANALYSIS.md (7.2K)
- FINAL_ANALYSIS_400_GAMES.md (9.1K)
- GAME_RULES_SIMULATION_DISCUSSION.md (11K)
- INFINITE_LOOP_ROOT_CAUSE_ANALYSIS.md (8.8K)
- MENTORS_FINAL_SUMMARY.md (6.8K)
- MENTOR_BONUSES_IMPLEMENTATION.md (5.0K)
- SIMULATION_REPORT.md (8.3K)
- SINGLE_DIE_OPTION_IMPLEMENTATION.md (3.7K)
- coup_bas_diversity_review.md (5.9K)
- value_balanced_analysis.md (6.3K)

**Total deletable: ~100K of analysis docs**

### Implementation/Feature Notes (obsolete)
- BIDIRECTIONAL_TRADING_FIX_RESULTS.md (5.3K)
- NEW_RULE_SINGLE_DIE_OPTION.md (2.6K)
- balance_improvements.md (4.0K)
- mentor_point_calculation.md (4.3K)
- rebalance_summary.md (4.5K)

**Total deletable: ~20K**

### Status/Guide Documents (old)
- 600_GAMES_VALIDATION_GUIDE.md (5.3K)
- QUICK_START_GUIDE.md (3.1K) - Superseded by README.md
- SIMULATOR_FIX_SUMMARY.md (4.0K)
- SIMULATOR_STATUS_MAY_11.md (4.1K)

**Total deletable: ~16K**

### Old Simulator Scripts (superseded by simulator.py)
- autocracy_simulator_600games.py (14K)
- autocracy_simulator_fixed.py (14K)
- autocracy_simulator_new_mentors.py (22K)
- autocracy_simulator_with_bonuses.py (19K)
- autocracy_simulator_with_coups_bas.py (17K)

**Total deletable: ~86K of code**

### Debug/Test Scripts (temporary development files)
- analyze_6limit.py (2.9K)
- analyze_new_mentors.py (5.7K)
- debug_single_game.py (3.8K)
- debug_trades.py (4.2K)
- diagnose_hang.py (2.0K)
- run_600_game_validation.py (3.7K)
- test_6_limit.py (1.9K)
- test_mentors_simple.py (2.2K)
- test_mentors_simple_v2.py (1.8K)
- test_simulator_debug.py (2.0K)

**Total deletable: ~30K of debug scripts**

### Other Files
- 90-Day_Execution_Calendar.csv (3.7K) - Unrelated to game
- mentors_restructured.csv (1.3K) - Superseded by mentors.csv

**Total deletable: ~5K**

## Cleanup Summary

**Total files to delete: ~258K**

This includes:
- 100K+ of historical analysis documents
- 86K of old simulator versions
- 30K of debug/test scripts
- Various other obsolete files

After cleanup, you'll have a clean project with:
- ✅ 6 focused reference documents (~15K)
- ✅ 1 production simulator (~17K)
- ✅ 1 source CSV (~1K)
- ✅ 1 README and cleanup guide (~7K)

**Total: ~40K of essential files vs 298K total**

## Recommended Cleanup Steps

### Option 1: Manual Deletion
```bash
# Delete old simulators
rm autocracy_simulator_*.py

# Delete debug scripts
rm analyze_*.py debug_*.py diagnose_*.py test_*.py run_*.py

# Delete old analysis files
rm *ANALYSIS*.md *DISCUSSION*.md *VALIDATION*.md *STATUS*.md *SUMMARY*.md

# Delete obsolete guides
rm QUICK_START_GUIDE.md MENTOR_BONUSES_IMPLEMENTATION.md NEW_RULE_*.md BIDIRECTIONAL_*.md

# Delete old feature notes
rm balance_improvements.md mentor_point_calculation.md rebalance_summary.md coup_bas_diversity_review.md value_balanced_analysis.md

# Delete unrelated files
rm 90-Day_Execution_Calendar.csv mentors_restructured.csv SINGLE_DIE_OPTION_IMPLEMENTATION.md
```

### Option 2: Archive First (Safer)
```bash
# Create archive of old files
mkdir archive_may_12
mv *ANALYSIS*.md autocracy_simulator_*.py debug_*.py test_*.py analyze_*.py archive_may_12/
```

## What Stays

### Essential Reference (Keep)
- ✅ GAME_RULES.md
- ✅ MENTORS_BONUSES.md
- ✅ DICE_CONFIGURATION.md
- ✅ COUP_BAS_CARDS.md
- ✅ INFLUENCE_CARDS.md
- ✅ MENTOR_BONUS_MECHANICS.md
- ✅ README.md
- ✅ CLEANUP_GUIDE.md

### Production Code (Keep)
- ✅ simulator.py
- ✅ mentors.csv

## Benefits of Cleanup

1. **Easier Navigation** - 8 focused files instead of 50+
2. **Faster Lookups** - Reference docs are clearly organized
3. **Better Maintenance** - Less clutter when making changes
4. **Clearer History** - Old debug artifacts removed
5. **Ready for Production** - Clean repository structure

## Implementation Safety

The new reference files were created by consolidating Notion pages, so they contain the same information as the original sources. All game mechanics are captured in the clean reference documents.

The new simulator.py is production-ready and implements all core mechanics (dice, influence calculation, reserve management, win conditions).
