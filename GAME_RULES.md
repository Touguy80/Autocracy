# Autocracy - Complete Game Rules

## Objective
**Win by collecting at least 1 card of each influence type** (1 Industrie, 1 Média, 1 Justice, 1 Armée, and 1 Politique) during your turn, before rolling the dice.

## Game Setup

### Player Order
The player who arrived last to the table goes first, then play proceeds clockwise.

### Initial Mentor Card Draw
1. Each player randomly draws 1 Mentor card and keeps it face down (secret from opponents)
2. All remaining Mentor cards are discarded (not used during the game)
3. Each player immediately receives their mentor's "Revealed" bonus cards

### Reserve
Remaining Influence and Coup Bas cards form the draw reserve:
- Coup Bas cards remain face down
- Players draw from the reserve to collect wins or reveal bonuses

## Turn Structure

### Actions Phase (Before Rolling Dice)
On your turn, before rolling dice, you may take as many of these actions as you want:
- **Trade influence** with other players using the official exchange rates
- **Play attack coup bas** cards (attack another player)
- Optionally play defensive coup bas cards (if attacked during another player's turn)

You are not required to take any actions—you can go straight to rolling dice.

### Revealing Your Mentor

You may reveal your Mentor card **at any point during your turn (before rolling dice)**. Once revealed, it cannot be hidden again—the revelation is permanent.

#### Revelation Process
When you reveal your Mentor:

1. **Hidden 1**: You immediately receive the Hidden 1 bonus card(s)
2. **Hidden 2**: Apply the Hidden 2 bonus according to its usage type:
   - **Piocher**: Draw the specified cards from the reserve (if available)
   - **Permanent**: The bonus becomes an active effect for the rest of the game
   - **Utiliser à la Révélation**: The specified coup bas effect is triggered immediately (NOT a card from the deck; cannot be defended against)

#### Strategic Use
- **Maximize Earnings**: Reveal before a strong dice roll to gain extra cards
- **Weaken Opponents**: Reveal to play a coup bas attack immediately on an opponent nearing victory
- See [MENTORS_BONUSES.md](MENTORS_BONUSES.md) for all mentor details and strategic timing

### Rolling Dice
**The dice roll marks the end of your turn.** No further actions are possible after rolling.

#### Single Die Option
Instead of rolling both dice, you may choose to roll only 1 die (your choice of which) and automatically receive 1 Coup Bas card instead of rolling the second die.

## Gaining Influence

### Calculation
For each influence type:
1. Add the matching dice result to your matching Influence cards
2. Divide the total by 2 (round down)
3. The result is your gain

**Rounding Rule**: Always round DOWN (0.5 → 0, 1.5 → 1, 2.5 → 2, etc.)

### Example Calculations
- You have 6 Industrie + 1 Média, roll Industrie + Justice
  - Industrie: (6 + 1) ÷ 2 = 3 cards gained
  - Justice: 0 cards (you have none to amplify)

- You have 5 Média + 3 Coup Bas, roll Coup Bas + Média
  - Média: (5 + 1) ÷ 2 = 3 cards gained
  - Coup Bas: 1 card gained

- You have 10 Industrie + 2 Média, roll Politique + Justice
  - You gain nothing (no matching cards)

### Reserve Limitation
You can only gain cards that are available in the reserve. If the reserve is depleted, you don't gain those cards.

## Trading Influence (Trafic d'Influence)

Trading occurs **during your turn, before rolling dice**. Any exchange direction is allowed.

### Official Exchange Rates
- 5 Industrie ↔ 1 Média
- 2 Média ↔ 1 Justice
- 2 Justice ↔ 1 Armée
- 2 Armées ↔ 1 Politique

Trades can go in either direction at these rates.

### ⚠️ CRITICAL RULE
**All trades are with the RESERVE, not with other players.**
- You give cards to the reserve
- You receive cards FROM the reserve
- **If the reserve doesn't have enough cards of the type you want, YOU CANNOT MAKE THE TRADE**

**Example:**
- You have 10 Industrie, want 2 Média
- Trade rate: 5 Industrie = 1 Média
- You give 10 Industrie to reserve, receive 2 Média
- BUT: If reserve only has 1 Média left, the trade is BLOCKED
- You can only trade 5 Industrie for 1 Média in this case

## Coup Bas (Dirty Tricks) Cards

### Gaining Coup Bas
When you roll a Coup Bas face:
- You gain 1 Coup Bas card (drawn randomly face down)

#### Double Coup Bas Bonus
If both dice show Coup Bas, you gain 3 Coup Bas cards instead.

### Hand Limit
Maximum of 6 Coup Bas cards in hand. Excess cards remain in the reserve.

### Playing Coup Bas

#### Attack Phase
You can play attack coup bas cards:
- **During your turn** (before rolling), against any player
- **During another player's turn** (if the coup bas allows it)

#### Defense Phase
When attacked, you may show a matching defensive coup bas card to block the attack. This is optional.

**Note**: Successfully defending does not prevent you from playing normally when your turn comes.

### Card Discard and Renewal
Used coup bas cards are discarded. When the reserve runs out of coup bas cards, discard pile cards are reshuffled back into play.

## Losing Influence (Coup Bas Effects)

If you cannot or choose not to defend against an attack, you lose cards as specified by the attack.

### Rounding for Losses
When losing cards:
- Divide your cards by 2 (round down)
- Same rule as gains: 0.5 → 0, 1.5 → 1, 2.5 → 2, etc.

## Coup Bas Card Details

See [COUP_BAS_CARDS.md](COUP_BAS_CARDS.md) for complete card descriptions.

## Influence Card Distribution

- Industrie: 60 cards
- Média: 24 cards
- Justice: 18 cards
- Armée: 12 cards
- Politique: 6 cards

**Total: 120 influence cards**

## Mentor Cards

See [MENTORS_BONUSES.md](MENTORS_BONUSES.md) for all mentor details and their bonuses.

## Dice Configuration

See [DICE_CONFIGURATION.md](DICE_CONFIGURATION.md) for face distribution on each die.
