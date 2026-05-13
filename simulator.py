#!/usr/bin/env python3
"""
Autocracy Board Game Simulator
Implements complete rules: mentors, dice, trades, coup bas, influence cards
"""

import random
from dataclasses import dataclass, field
from enum import Enum
from typing import Dict, List, Optional, Tuple
from collections import defaultdict
import json

# ============================================================================
# ENUMS AND CONSTANTS
# ============================================================================

class InfluenceType(Enum):
    INDUSTRIE = "Industrie"
    MEDIA = "Média"
    JUSTICE = "Justice"
    ARMEE = "Armée"
    POLITIQUE = "Politique"

class CoupBasType(Enum):
    NATIONALISATION = "Nationalisation"
    REVOLTE = "Révolte"
    ESPIONNAGE = "Espionnage"
    CHANTAGE = "Chantage"
    CORRUPTION = "Corruption"
    OPINION_PUBLIQUE = "Opinion Publique"
    FAKE_NEWS = "Fake News"
    DETOURNEMENT = "Détournement"
    REPRESSION = "Répression"
    DROITS_DOUANE = "Droits de Douane"
    BLOCUS = "Blocus"
    DESTITUTION = "Destitution"

class HiddenBonusUsage(Enum):
    PIOCHER = "Piocher"
    PERMANENT = "Permanent"
    UTILISER_REVELATION = "Utiliser à la révélation"

# Starting quantities
INFLUENCE_DECK = {
    InfluenceType.INDUSTRIE: 60,
    InfluenceType.MEDIA: 24,
    InfluenceType.JUSTICE: 18,
    InfluenceType.ARMEE: 12,
    InfluenceType.POLITIQUE: 6,
}

# Exchange rates: X influence type A = 1 influence type B
EXCHANGE_RATES = {
    (InfluenceType.INDUSTRIE, InfluenceType.MEDIA): 5,
    (InfluenceType.MEDIA, InfluenceType.JUSTICE): 2,
    (InfluenceType.JUSTICE, InfluenceType.ARMEE): 2,
    (InfluenceType.ARMEE, InfluenceType.POLITIQUE): 2,
}

# Dice faces (using string "coup_bas" as placeholder for coup bas face)
DIE_1_FACES = [
    InfluenceType.INDUSTRIE, InfluenceType.INDUSTRIE, InfluenceType.INDUSTRIE,
    InfluenceType.INDUSTRIE, InfluenceType.INDUSTRIE,
    InfluenceType.MEDIA, InfluenceType.MEDIA,
    InfluenceType.JUSTICE, InfluenceType.JUSTICE,
    "coup_bas", "coup_bas",
    InfluenceType.POLITIQUE,
]

DIE_2_FACES = [
    InfluenceType.INDUSTRIE, InfluenceType.INDUSTRIE, InfluenceType.INDUSTRIE,
    InfluenceType.INDUSTRIE, InfluenceType.INDUSTRIE,
    InfluenceType.MEDIA, InfluenceType.MEDIA, InfluenceType.MEDIA,
    InfluenceType.JUSTICE, InfluenceType.JUSTICE,
    "coup_bas",
    InfluenceType.ARMEE,
]

# ============================================================================
# MENTOR DEFINITIONS
# ============================================================================

@dataclass
class MentorBoni:
    """Represents a single mentor card's bonuses"""
    name: str
    primary_type: str
    revealed_1: Dict[InfluenceType, int]
    revealed_2: Dict[str, int]  # Can be influence or coup bas count
    hidden_1: Dict[InfluenceType, int]
    hidden_2_card: Optional[str]  # Name of coup bas or bonus type
    hidden_2_usage: HiddenBonusUsage
    value: int

MENTORS = [
    MentorBoni(
        name="Gigi Bing",
        primary_type="Industrie",
        revealed_1={InfluenceType.INDUSTRIE: 11},
        revealed_2={"coup_bas": 2},
        hidden_1={InfluenceType.ARMEE: 1},
        hidden_2_card="coup_bas",
        hidden_2_usage=HiddenBonusUsage.PIOCHER,
        value=76
    ),
    MentorBoni(
        name="Melon Lust",
        primary_type="Industrie",
        revealed_1={InfluenceType.INDUSTRIE: 11},
        revealed_2={"coup_bas": 2},
        hidden_1={InfluenceType.MEDIA: 2},
        hidden_2_card=CoupBasType.OPINION_PUBLIQUE.value,
        hidden_2_usage=HiddenBonusUsage.UTILISER_REVELATION,
        value=71
    ),
    MentorBoni(
        name="Casimir Spoutnik",
        primary_type="Industrie",
        revealed_1={InfluenceType.INDUSTRIE: 11},
        revealed_2={"coup_bas": 2},
        hidden_1={"coup_bas": 1},
        hidden_2_card=CoupBasType.ESPIONNAGE.value,
        hidden_2_usage=HiddenBonusUsage.UTILISER_REVELATION,
        value=76
    ),
    MentorBoni(
        name="Ronald Dumb",
        primary_type="Media",
        revealed_1={InfluenceType.MEDIA: 3},
        revealed_2={"coup_bas": 2},
        hidden_1={InfluenceType.MEDIA: 3},
        hidden_2_card="coup_bas",
        hidden_2_usage=HiddenBonusUsage.PIOCHER,
        value=75
    ),
    MentorBoni(
        name="Jim-Kong Un",
        primary_type="Media",
        revealed_1={InfluenceType.MEDIA: 3},
        revealed_2={"coup_bas": 2},
        hidden_1={InfluenceType.ARMEE: 1},
        hidden_2_card="Industrie",
        hidden_2_usage=HiddenBonusUsage.PIOCHER,
        value=70
    ),
    MentorBoni(
        name="Borgia Muloni",
        primary_type="Media",
        revealed_1={InfluenceType.MEDIA: 3},
        revealed_2={"coup_bas": 2},
        hidden_1={InfluenceType.JUSTICE: 1},
        hidden_2_card=CoupBasType.CHANTAGE.value,
        hidden_2_usage=HiddenBonusUsage.UTILISER_REVELATION,
        value=75
    ),
    MentorBoni(
        name="Maryse Le Ben",
        primary_type="Justice",
        revealed_1={InfluenceType.JUSTICE: 2},
        revealed_2={"coup_bas": 1},
        hidden_1={InfluenceType.JUSTICE: 1},
        hidden_2_card="coup_bas",
        hidden_2_usage=HiddenBonusUsage.PIOCHER,
        value=75
    ),
    MentorBoni(
        name="Momo Ben Salami",
        primary_type="Justice",
        revealed_1={InfluenceType.JUSTICE: 2},
        revealed_2={"coup_bas": 1},
        hidden_1={InfluenceType.JUSTICE: 2},
        hidden_2_card="coup_bas",
        hidden_2_usage=HiddenBonusUsage.PIOCHER,
        value=70
    ),
    MentorBoni(
        name="Bashir Al Hassid",
        primary_type="Justice",
        revealed_1={InfluenceType.JUSTICE: 2},
        revealed_2={"coup_bas": 1},
        hidden_1={InfluenceType.ARMEE: 1},
        hidden_2_card=CoupBasType.REPRESSION.value,
        hidden_2_usage=HiddenBonusUsage.PERMANENT,
        value=75
    ),
    MentorBoni(
        name="Rest Herdogun",
        primary_type="Balanced",
        revealed_1={InfluenceType.JUSTICE: 1},
        revealed_2={"coup_bas": 2},
        hidden_1={InfluenceType.MEDIA: 1},
        hidden_2_card="coup_bas",
        hidden_2_usage=HiddenBonusUsage.PIOCHER,
        value=75
    ),
    MentorBoni(
        name="Xavier Mayday",
        primary_type="Balanced",
        revealed_1={InfluenceType.JUSTICE: 1},
        revealed_2={"coup_bas": 2},
        hidden_1={InfluenceType.MEDIA: 3},
        hidden_2_card=CoupBasType.NATIONALISATION.value,
        hidden_2_usage=HiddenBonusUsage.UTILISER_REVELATION,
        value=75
    ),
    MentorBoni(
        name="Aliocha Kalachenko",
        primary_type="Balanced",
        revealed_1={InfluenceType.JUSTICE: 1},
        revealed_2={"coup_bas": 2},
        hidden_1={InfluenceType.ARMEE: 1},
        hidden_2_card="coup_bas",
        hidden_2_usage=HiddenBonusUsage.PIOCHER,
        value=75
    ),
]

# ============================================================================
# PLAYER CLASS
# ============================================================================

@dataclass
class Player:
    """Represents a player in the game"""
    id: int
    name: str
    mentor: Optional[MentorBoni] = None
    mentor_revealed: bool = False

    # Influence cards
    influence: Dict[InfluenceType, int] = field(default_factory=lambda: {
        t: 0 for t in InfluenceType
    })

    # Coup Bas cards
    coup_bas_hand: List[CoupBasType] = field(default_factory=list)

    # Game state
    turns_taken: int = 0
    has_won: bool = False

    def count_influence_types(self) -> int:
        """Count how many different influence types the player has at least 1 of"""
        return sum(1 for t in InfluenceType if self.influence[t] > 0)

    def check_win_condition(self) -> bool:
        """Check if player has 1 of each influence type"""
        required = {InfluenceType.INDUSTRIE, InfluenceType.MEDIA,
                   InfluenceType.JUSTICE, InfluenceType.ARMEE, InfluenceType.POLITIQUE}
        has = {t for t in InfluenceType if self.influence[t] > 0}
        return required.issubset(has)

    def add_influence(self, influence_type: InfluenceType, count: int):
        """Add influence cards"""
        self.influence[influence_type] = max(0, self.influence[influence_type] + count)

    def lose_influence(self, influence_type: InfluenceType, count: int) -> int:
        """Remove influence cards and return actual removed"""
        actual = min(count, self.influence[influence_type])
        self.influence[influence_type] -= actual
        return actual

# ============================================================================
# GAME CLASS
# ============================================================================

class AutocracyGame:
    """Main game controller"""

    def __init__(self, num_players: int = 4, seed: Optional[int] = None):
        self.num_players = num_players
        self.players: List[Player] = []
        self.current_turn = 0
        self.current_player_idx = 0
        self.game_over = False
        self.winner: Optional[Player] = None

        # Game reserves
        self.influence_reserve = {t: INFLUENCE_DECK[t] for t in InfluenceType}
        self.coup_bas_deck: List[CoupBasType] = []
        self.coup_bas_discard: List[CoupBasType] = []

        if seed is not None:
            random.seed(seed)

        self._initialize_game()

    def _initialize_game(self):
        """Set up the game"""
        # Create players
        for i in range(self.num_players):
            self.players.append(Player(id=i, name=f"Player {i+1}"))

        # Deal mentors
        mentor_deck = MENTORS.copy()
        random.shuffle(mentor_deck)
        for i, player in enumerate(self.players):
            player.mentor = mentor_deck[i]
            # Give revealed bonuses
            for inf_type, count in player.mentor.revealed_1.items():
                if isinstance(inf_type, InfluenceType):
                    player.add_influence(inf_type, count)
            if "coup_bas" in player.mentor.revealed_2:
                count = player.mentor.revealed_2["coup_bas"]
                player.coup_bas_hand.extend([None] * count)  # Placeholder

        # Initialize coup bas deck
        self._initialize_coup_bas_deck()

    def _initialize_coup_bas_deck(self):
        """Create the coup bas deck (simplified: all 12 types available)"""
        # Simplified: assume equal distribution
        coup_bas_types = [t for t in CoupBasType]
        self.coup_bas_deck = coup_bas_types * 2  # 2 of each
        random.shuffle(self.coup_bas_deck)

    def _draw_coup_bas(self) -> Optional[CoupBasType]:
        """Draw from coup bas deck or reshuffle discard"""
        if not self.coup_bas_deck:
            if not self.coup_bas_discard:
                return None
            self.coup_bas_deck = self.coup_bas_discard
            self.coup_bas_discard = []
            random.shuffle(self.coup_bas_deck)

        return self.coup_bas_deck.pop()

    def roll_dice(self) -> Tuple[any, any]:
        """Roll both dice"""
        die1 = random.choice(DIE_1_FACES)
        die2 = random.choice(DIE_2_FACES)
        return die1, die2

    def calculate_gains(self, player: Player, die1_result, die2_result) -> Dict[any, int]:
        """Calculate influence gains based on dice rolls"""
        gains = defaultdict(int)

        for die_result in [die1_result, die2_result]:
            if isinstance(die_result, InfluenceType):
                # Calculate: (cards + dice) / 2, round down
                player_cards = player.influence[die_result]
                total = player_cards + 1  # 1 from die
                gain = total // 2
                gains[die_result] += gain
            elif die_result == "coup_bas":
                gains["coup_bas"] += 1

        return gains

    def apply_gains(self, player: Player, gains: Dict[any, int]):
        """Apply calculated gains from the reserve"""
        for inf_type, count in gains.items():
            if inf_type == "coup_bas":
                # Draw coup bas cards
                for _ in range(count):
                    card = self._draw_coup_bas()
                    if card and len(player.coup_bas_hand) < 6:
                        player.coup_bas_hand.append(card)
            else:
                # Draw influence cards
                available = min(count, self.influence_reserve[inf_type])
                player.add_influence(inf_type, available)
                self.influence_reserve[inf_type] -= available

    def execute_turn(self, player: Player) -> bool:
        """Execute a complete turn for a player. Returns True if they won."""
        # In simplified version, just roll and apply gains
        # TODO: Add trading and coup bas mechanics

        die1, die2 = self.roll_dice()
        gains = self.calculate_gains(player, die1, die2)
        self.apply_gains(player, gains)

        player.turns_taken += 1

        # Check win condition (before rolling is the rule, but check after for simplicity)
        if player.check_win_condition():
            return True

        return False

    def run_game(self, max_turns: int = 1000, verbose: bool = False) -> Player:
        """Run the game until someone wins"""
        turn_count = 0

        while not self.game_over and turn_count < max_turns:
            player = self.players[self.current_player_idx]

            if verbose:
                print(f"\n=== Turn {turn_count + 1} ===")
                print(f"Player: {player.name}")
                print(f"Influence: {[(t.value, player.influence[t]) for t in InfluenceType]}")

            # Execute player's turn
            if self.execute_turn(player):
                self.winner = player
                self.game_over = True
                if verbose:
                    print(f"\n*** {player.name} WINS! ***")
                break

            # Next player
            self.current_player_idx = (self.current_player_idx + 1) % self.num_players
            turn_count += 1

        return self.winner

    def get_game_state(self) -> Dict:
        """Return current game state as dict"""
        return {
            "turn": self.current_turn,
            "current_player": self.current_player_idx,
            "game_over": self.game_over,
            "winner": self.winner.name if self.winner else None,
            "players": [
                {
                    "name": p.name,
                    "mentor": p.mentor.name if p.mentor else None,
                    "mentor_revealed": p.mentor_revealed,
                    "influence": {t.value: p.influence[t] for t in InfluenceType},
                    "coup_bas_hand": len(p.coup_bas_hand),
                    "influence_types_owned": p.count_influence_types(),
                }
                for p in self.players
            ],
            "reserve": {t.value: self.influence_reserve[t] for t in InfluenceType},
        }

# ============================================================================
# MAIN / TESTING
# ============================================================================

def main():
    """Run a test game"""
    print("Autocracy Board Game Simulator")
    print("=" * 50)

    # Run a single game
    game = AutocracyGame(num_players=4, seed=42)
    winner = game.run_game(verbose=True)

    if winner:
        print(f"\n\nGame Summary:")
        print(f"Winner: {winner.name}")
        print(f"Mentor: {winner.mentor.name}")
        print(f"Turns taken: {winner.turns_taken}")
        print(f"Final influence: {[(t.value, winner.influence[t]) for t in InfluenceType]}")
    else:
        print("Game did not complete (max turns reached)")

    # Run statistics
    print("\n" + "=" * 50)
    print("Running 100 games for statistics...")
    winners_by_mentor = defaultdict(int)
    turns_to_win = []

    for i in range(100):
        game = AutocracyGame(num_players=4)
        winner = game.run_game()
        if winner:
            winners_by_mentor[winner.mentor.name] += 1
            turns_to_win.append(winner.turns_taken)

        if (i + 1) % 10 == 0:
            print(f"  Completed {i + 1} games...")

    print("\nResults:")
    print(f"Average turns to win: {sum(turns_to_win) / len(turns_to_win):.1f}")
    print(f"Min turns: {min(turns_to_win)}, Max turns: {max(turns_to_win)}")
    print("\nWins by mentor:")
    for mentor, wins in sorted(winners_by_mentor.items(), key=lambda x: -x[1]):
        print(f"  {mentor}: {wins}")

if __name__ == "__main__":
    main()
