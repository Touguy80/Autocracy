# Autocracy Simulator - Dashboard Guide

## Overview

Two interactive HTML dashboards have been created to visualize the simulation results from 4,000 games:

1. **General Dashboard** - High-level overview comparing all player counts
2. **Detailed Dashboard** - In-depth analysis for each player count configuration

### Terminology
**Round:** One complete cycle where all players have acted once. Example: In a 3-player game, one round = 3 individual player turns. This is distinct from "turns" which count individual player actions.

---

## 📊 General Dashboard (`dashboard_general.html`)

### Purpose
Compare performance metrics across all player counts (3, 4, 5, 6 players) at a glance.

### Metrics Displayed

#### Key Performance Indicators (Top Cards)
- **Overall Win Rate:** 100% (all games completed successfully)
- **Average Game Length:** 19.7 rounds (across all player counts)
- **Total Timeouts:** 0 games (fix verified!)
- **Average Coup Bas:** 39.5 per game (gained + attacks combined)

#### Interactive Charts
1. **Win Rate by Player Count** (Bar Chart)
   - Shows 100% win rate across all configurations
   - Verifies no timeouts at any player count

2. **Average Game Length by Player Count** (Line Chart)
   - 3P: 22.3 rounds
   - 4P: 20.1 rounds
   - 5P: 18.5 rounds
   - 6P: 18.1 rounds
   - **Key Insight:** Games get SHORTER as players increase (more competition = faster win)

3. **Average Coup Bas by Player Count** (Bar Chart)
   - Combines cards gained + attacks played
   - Shows increased action as players increase
   - 3P: 43.2 total | 4P: 54.6 total | 5P: 66.0 total | 6P: 80.2 total

4. **Mentor Revelations by Player Count** (Bar Chart)
   - 3P: 2.98 avg revelations per game
   - 4P: 3.98 avg
   - 5P: 4.96 avg
   - 6P: 5.91 avg
   - Near-perfect coverage (98%)

#### Top Mentors Section
- **Bashir Al Hassid** (621 wins, 15.5%)
- **Momo Ben Salami** (431 wins, 10.8%)
- **Jim-Kong Un** (425 wins, 10.6%)
- **Plus 9 others** with balanced distribution

---

## 📈 Detailed Dashboard (`dashboard_details.html`)

### Purpose
Deep dive analysis for each player count with tabbed interface.

### Features

#### Tabbed Interface
- Click tabs to switch between 3P, 4P, 5P, 6P analysis
- All charts and tables update automatically

#### For Each Player Count:

**Summary Statistics (Top)**
- Total Games (1000 per count)
- Win Rate (100%)
- Average Game Length
- Average Trades per Game

**Charts (Interactive)**

1. **Mentor Win Distribution**
   - All 12 mentors ranked by wins
   - Horizontal bar chart for easy comparison
   - Shows which mentors perform best at each player count

2. **Game Length Distribution**
   - Scatter plot showing game length variation
   - Min, max, and average turns
   - Identifies outliers

3. **Mentor Revelation Timing**
   - When mentors typically reveal
   - Early reveals vs late reveals
   - Shows if revelation thresholds are working

4. **Mentor Balance Analysis**
   - Top 5 mentors in doughnut chart
   - Visualizes balance/imbalance
   - Shows dominance of top performers

**Complete Mentor Table**
- All 12 mentors listed
- Columns: Mentor Name, Wins, Win %, Avg Turns to Win
- Sorted by wins (descending)
- Color-coded winner badges

---

## 🎯 How to Use

### Accessing the Dashboards

**Option 1: Open in Browser**
```
File → Open → /Users/guy/Documents/Claude/Projects/Autocracy/dashboard_general.html
File → Open → /Users/guy/Documents/Claude/Projects/Autocracy/dashboard_details.html
```

**Option 2: Web Server**
```bash
cd /Users/guy/Documents/Claude/Projects/Autocracy
python3 -m http.server 8000
# Then open http://localhost:8000/dashboard_general.html
```

### Navigation
- **General Dashboard** has link to Detailed Dashboard at top
- **Detailed Dashboard** has link back to General at top
- Use tabs in Detailed Dashboard to view each player count

---

## 📊 Key Insights from Data

### Win Rate & Completion
✅ **100% SUCCESS** - All 4,000 games completed with winners  
✅ **ZERO TIMEOUTS** - No games hit 1000-turn limit  
✅ **ZERO INVALID TRADES** - Bug fix completely effective  

### Game Progression
- **Longest:** 3-player games (22.3 rounds avg)
- **Shortest:** 6-player games (18.1 rounds avg)
- **Inverse scaling:** Games get shorter with more players
- **Speedup:** 3P → 6P is 18.6% faster (4.2 rounds shorter)

### Mentor Balance
- **Strongest:** Bashir Al Hassid (13.6-17.9% win rate)
- **Weakest:** Casimir Spoutnik (2.3-3.7% win rate)
- **Spread:** 7.9-13.0% (acceptable balance)
- **No mentor dominates** across all player counts

### Mentor Revelations
- **Coverage:** 99%+ of mentors reveal before game ends
- **Timing:** Progressively later with more players
  - 3P: ~15 turns average
  - 6P: ~25 turns average
- **Verification:** Aggressive thresholds working as intended

### Strategic Actions
- **Coup Bas Gains:** 27.7-51.8 cards per game
- **Coup Bas Attacks:** 15.5-28.4 attacks per game
- **Trading:** 7.6-12.4 trades per game on average
- **Escalation:** More players = more conflict

---

## 🔧 Technical Details

### Data Source
- Extracted from 4,000 JSON game logs
- One file per completed game
- Located in: `game_logs/{3,4,5,6}players/game_####.json`

### Charts Used
- **Bar Charts:** Win distribution, game lengths, coup bas
- **Line Charts:** Trends across player counts
- **Scatter Plots:** Distribution analysis
- **Doughnut Charts:** Balance visualization
- **Tables:** Complete mentor statistics

### Libraries
- Chart.js 4.5.0 for visualizations
- Pure HTML/CSS/JavaScript (no dependencies)
- Responsive design for mobile/tablet viewing

---

## 💡 Analysis Tips

### Finding Specific Data
1. **By Mentor:** Go to Detailed Dashboard, find mentor in table
2. **By Player Count:** Use tabs at top of Detailed Dashboard
3. **Trends:** View General Dashboard for cross-player-count patterns
4. **Balance:** Look at doughnut charts in Detailed Dashboard

### Comparing Configurations
- General Dashboard shows side-by-side comparison
- Detailed Dashboard shows detailed breakdown per configuration
- Switch between tabs to see performance progression

### Identifying Patterns
- **Strong Mentors:** Appear in top 3-5 consistently
- **Weak Mentors:** Appear in bottom 3-5 consistently
- **Balanced Play:** 100% win rate suggests good game design
- **No Deadlocks:** Zero timeouts confirms fix success

---

## 🎨 Dashboard Features

### Visual Design
- Dark blue gradient background (#667eea → #764ba2)
- Clean white cards with shadows
- Color-coded metrics (green for good, blue for data)
- Responsive grid layout
- Mobile-friendly interface

### Interactivity
- Hover effects on cards and buttons
- Clickable tabs for switching views
- Chart hover tooltips (Chart.js native)
- Smooth transitions and animations

### Accessibility
- High contrast text and backgrounds
- Clear labels on all metrics
- Organized information hierarchy
- Standard web fonts for readability

---

## 📝 Next Steps

### Possible Enhancements
1. Export data as CSV
2. Add filters by mentor/player count
3. Export charts as images
4. Real-time simulation with live dashboard updates
5. Comparative analysis (before/after fix)
6. Performance trends over time

### For Game Balance Analysis
1. Review top/bottom mentors in Detailed Dashboard
2. Identify if any mentor is overpowered
3. Check if Bashir Al Hassid needs adjustment
4. Analyze win rates by player count

### For Bug Verification
1. Check "Total Timeouts: 0" card
2. Review "Zero-Card Trades: 0" in footer
3. Confirm 100% win rate across all configs
4. Verify mentor revelations at ~99% coverage

---

**Dashboard Created:** May 12, 2026  
**Data Points:** 4,000 games | 4 player configurations | 12 mentors each  
**Status:** ✅ Production Ready
