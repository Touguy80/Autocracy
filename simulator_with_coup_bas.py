#!/usr/bin/env python3
"""
Autocracy Board Game Simulator with Coup Bas Effects
Implements: mentors, dice, trades (simplified), coup bas attacks/defense
"""

import random
from dataclasses import dataclass, field
from enum import Enum
from typing import Dict, List, Optional, Tuple, Set
from collections import defaultdict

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

# Dice faces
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
    revealed_2: Dict[str, int]
    hidden_1: Dict[InfluenceType, int]
    hidden_2_card: Optional[str]
    hidden_2_usage: HiddenBonusUsage
    value: int

MENTORS = [
    MentorBoni(
        name="Gigi Bing", primary_type="Industrie",
        revealed_1={InfluenceType.INDUSTRIE: 11},
        revealed_2={"coup_bas": 2},
        hidden_1={InfluenceType.ARMEE: 1},
        hidden_2_card="coup_bas",
        hidden_2_usage=HiddenBonusUsage.PIOCHER, value=76
    ),
    MentorBoni(
        name="Melon Lust", primary_type="Industrie",
        revealed_1={InfluenceType.INDUSTRIE: 11},
        revealed_2={"coup_bas": 2},
        hidden_1={InfluenceType.MEDIA: 2},
        hidden_2_card=CoupBasType.OPINION_PUBLIQUE.value,
        hidden_2_usage=HiddenBonusUsage.UTILISER_REVELATION, value=71
    ),
    MentorBoni(
        name="Casimir Spoutnik", primary_type="Industrie",
        revealed_1={InfluenceType.INDUSTRIE: 11},
        revealed_2={"coup_bas": 2},
        hidden_1={"coup_bas": 1},
        hidden_2_card=CoupBasType.ESPIONNAGE.value,
        hidden_2_usage=HiddenBonusUsage.UTILISER_REVELATION, value=76
    ),
    MentorBoni(
        name="Ronald Dumb", primary_type="Media",
        revealed_1={InfluenceType.MEDIA: 3},
        revealed_2={"coup_bas": 2},
        hidden_1={InfluenceType.MEDIA: 3},
        hidden_2_card="coup_bas",
        hidden_2_usage=HiddenBonusUsage.PIOCHER, value=75
    ),
    MentorBoni(
        name="Jim-Kong Un", primary_type="Media",
        revealed_1={InfluenceType.MEDIA: 3},
        revealed_2={"coup_bas": 2},
        hidden_1={InfluenceType.ARMEE: 1},
        hidden_2_card="Industrie",
        hidden_2_usage=HiddenBonusUsage.PIOCHER, value=70
    ),
    MentorBoni(
        name="Borgia Muloni", primary_type="Media",
        revealed_1={InfluenceType.MEDIA: 3},
        revealed_2={"coup_bas": 2},
        hidden_1={InfluenceType.JUSTICE: 1},
        hidden_2_card=CoupBasType.CHANTAGE.value,
        hidden_2_usage=HiddenBonusUsage.UTILISER_REVELATION, value=75
    ),
    MentorBoni(
        name="Maryse Le Ben", primary_type="Justice",
        revealed_1={InfluenceType.JUSTICE: 2},
        revealed_2={"coup_bas": 1},
        hidden_1={InfluenceType.JUSTICE: 1},
        hidden_2_card="coup_bas",
        hidden_2_usage=HiddenBonusUsage.PIOCHER, value=75
    ),
    MentorBoni(
        name="Momo Ben Salami", primary_type="Justice",
        revealed_1={InfluenceType.JUSTICE: 2},
        revealed_2={"coup_bas": 1},
        hidden_1={InfluenceType.JUSTICE: 2},
        hidden_2_card="coup_bas",
        hidden_2_usage=HiddenBonusUsage.PIOCHER, value=70
    ),
    MentorBoni(
        name="Bashir Al Hassid", primary_type="Justice",
        revealed_1={InfluenceType.JUSTICE: 2},
        revealed_2={"coup_bas": 1},
        hidden_1={InfluenceType.ARMEE: 1},
        hidden_2_card=CoupBasType.REPRESSION.value,
        hidden_2_usage=HiddenBonusUsage.PERMANENT, value=75
    ),
    MentorBoni(
        name="Rest Herdogun", primary_type="Balanced",
        revealed_1={InfluenceType.JUSTICE: 1},
        revealed_2={"coup_bas": 2},
        hidden_1={InfluenceType.MEDIA: 1},
        hidden_2_card="coup_bas",
        hidden_2_usage=HiddenBonusUsage.PIOCHER, value=75
    ),
    MentorBoni(
        name="Xavier Mayday", primary_type="Balanced",
        revealed_1={InfluenceType.JUSTICE: 1},
        revealed_2={"coup_bas": 2},
        hidden_1={InfluenceType.MEDIA: 3},
        hidden_2_card=CoupBasType.NATIONALISATION.value,
        hidden_2_usage=HiddenBonusUsage.UTILISER_REVELATION, value=75
    ),
    MentorBoni(
        name="Aliocha Kalachenko", primary_type="Balanced",
        revealed_1={InfluenceType.JUSTICE: 1},
        revealed_2={"coup_bas": 2},
        hidden_1={InfluenceType.ARMEE: 1},
        hidden_2_card="coup_bas",
        hidden_2_usage=HiddenBonusUsage.PIOCHER, value=75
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
    skipped_next_turn: bool = False
    has_repression: bool = False  # Permanent from Bashir Al Hassid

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

    def has_coup_bas(self, coup_type: CoupBasType) -> bool:
        """Check if player has specific coup bas card"""
        return coup_type in self.coup_bas_hand

    def remove_coup_bas(self, coup_type: CoupBasType) -> bool:
        """Remove coup bas from hand (return True if successful)"""
        if coup_type in self.coup_bas_hand:
            self.coup_bas_hand.remove(coup_type)
            return True
        return False

# ============================================================================
# GAME CLASS WITH COUP BAS EFFECTS
# ============================================================================

class AutocracyGame:
    """Main game controller with coup bas mechanics"""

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
                for _ in range(count):
                    coup_card = self._draw_coup_bas()
                    if coup_card:
                        player.coup_bas_hand.append(coup_card)

        self._initialize_coup_bas_deck()

    def _initialize_coup_bas_deck(self):
        """Create the coup bas deck"""
        coup_bas_types = [t for t in CoupBasType]
        # Create 2-3 copies of each for variety
        self.coup_bas_deck = coup_bas_types * 2
        random.shuffle(self.coup_bas_deck)

    def _draw_coup_bas(self) -> Optional[CoupBasType]:
        """Draw from coup bas deck or reshuffle discard"""
        if not self.coup_bas_deck:
            if not self.coup_bas_discard:
                return None
            self.coup_bas_deck = self.coup_bas_discard
            self.coup_bas_discard = []
            random.shuffle(self.coup_bas_deck)

        if self.coup_bas_deck:
            return self.coup_bas_deck.pop()
        return None

    def _discard_coup_bas(self, coup_type: CoupBasType):
        """Discard a coup bas card"""
        self.coup_bas_discard.append(coup_type)

    def roll_dice(self) -> Tuple:
        """Roll both dice"""
        die1 = random.choice(DIE_1_FACES)
        die2 = random.choice(DIE_2_FACES)
        return die1, die2

    def calculate_gains(self, player: Player, die1_result, die2_result) -> Dict:
        """Calculate influence gains based on dice rolls"""
        gains = defaultdict(int)

        for die_result in [die1_result, die2_result]:
            if isinstance(die_result, InfluenceType):
                player_cards = player.influence[die_result]
                total = player_cards + 1
                gain = total // 2
                gains[die_result] += gain
            elif die_result == "coup_bas":
                gains["coup_bas"] += 1

        return gains

    def apply_gains(self, player: Player, gains: Dict) -> Dict:
        """Apply calculated gains from reserve. Return actual gains."""
        actual_gains = defaultdict(int)

        for inf_type, count in gains.items():
            if inf_type == "coup_bas":
                for _ in range(count):
                    if len(player.coup_bas_hand) < 6:  # Hand limit
                        card = self._draw_coup_bas()
                        if card:
                            player.coup_bas_hand.append(card)
                            actual_gains["coup_bas"] += 1
            else:
                available = min(count, self.influence_reserve[inf_type])
                player.add_influence(inf_type, available)
                self.influence_reserve[inf_type] -= available
                actual_gains[inf_type] = available

        return actual_gains

    # ========================================================================
    # COUP BAS EFFECTS
    # ========================================================================

    def resolve_nationalisation(self, attacker: Player, defender: Player):
        """Steal half of Industrie OR Média from defender"""
        # Defender can use Corruption to redirect
        if defender.has_coup_bas(CoupBasType.CORRUPTION):
            # Randomly redirect to another player
            other_players = [p for p in self.players if p.id != attacker.id and p.id != defender.id]
            if other_players:
                target = random.choice(other_players)
                defender.remove_coup_bas(CoupBasType.CORRUPTION)
                self._discard_coup_bas(CoupBasType.CORRUPTION)
                return self.resolve_nationalisation(attacker, target)

        # Defender chooses which type to lose (we randomize)
        target_type = random.choice([InfluenceType.INDUSTRIE, InfluenceType.MEDIA])
        stolen = defender.influence[target_type] // 2
        defender.lose_influence(target_type, stolen)
        attacker.add_influence(target_type, stolen)

    def resolve_revolte(self, attacker: Player, defender: Player):
        """Steal half of any influence type (except Politique)"""
        # Defender can use Répression to block if they have Armée
        if defender.has_repression and defender.influence[InfluenceType.ARMEE] > 0:
            return  # Attack blocked

        # Choose random influence type (except Politique)
        valid_types = [t for t in InfluenceType if t != InfluenceType.POLITIQUE]
        target_type = random.choice(valid_types)
        stolen = defender.influence[target_type] // 2
        defender.lose_influence(target_type, stolen)
        attacker.add_influence(target_type, stolen)

    def resolve_espionnage(self, attacker: Player, defender: Player):
        """Spy on 2 of defender's coup bas, steal 1"""
        if len(defender.coup_bas_hand) < 2:
            # Can't spy, steal nothing
            return

        # Spy on 2 random cards
        spied = random.sample(defender.coup_bas_hand, min(2, len(defender.coup_bas_hand)))
        if spied:
            stolen = random.choice(spied)
            if defender.remove_coup_bas(stolen):
                attacker.coup_bas_hand.append(stolen)

    def resolve_chantage(self, attacker: Player, defender: Player):
        """Take any single card from defender (influence or coup bas)"""
        # Can be defended with Chantage
        if defender.has_coup_bas(CoupBasType.CHANTAGE):
            defender.remove_coup_bas(CoupBasType.CHANTAGE)
            self._discard_coup_bas(CoupBasType.CHANTAGE)
            return

        # Randomly steal influence or coup bas
        if random.random() < 0.5 and defender.coup_bas_hand:
            # Steal coup bas
            stolen = random.choice(defender.coup_bas_hand)
            defender.remove_coup_bas(stolen)
            attacker.coup_bas_hand.append(stolen)
        else:
            # Steal influence
            types_available = [t for t in InfluenceType if defender.influence[t] > 0]
            if types_available:
                target_type = random.choice(types_available)
                defender.lose_influence(target_type, 1)
                attacker.add_influence(target_type, 1)

    def resolve_opinion_publique(self, player: Player, gains: Dict) -> Dict:
        """Double influence gains on this turn"""
        doubled_gains = {}
        for key, count in gains.items():
            if key != "coup_bas":
                doubled_gains[key] = count * 2
            else:
                doubled_gains[key] = count
        return doubled_gains

    def resolve_fake_news(self, attacker: Player, target: Player):
        """Make target skip their next turn"""
        target.skipped_next_turn = True

    def resolve_detournement(self, attacker: Player, defender: Player, gains: Dict) -> Dict:
        """Steal opponent's gains during their turn"""
        # This is called before gains are applied
        stolen_gains = {}
        for key, count in gains.items():
            if key != "coup_bas":
                stolen_count = count
                gains[key] = 0  # Defender loses all gains
                stolen_gains[key] = stolen_count

        # Apply stolen gains to attacker
        for inf_type, count in stolen_gains.items():
            available = min(count, self.influence_reserve[inf_type])
            attacker.add_influence(inf_type, available)
            self.influence_reserve[inf_type] -= available

        return gains

    def resolve_droits_douane(self, attacker: Player, defender: Player, gains: Dict) -> Dict:
        """Halve Industrie and Média gains"""
        if InfluenceType.INDUSTRIE in gains:
            gains[InfluenceType.INDUSTRIE] //= 2
        if InfluenceType.MEDIA in gains:
            gains[InfluenceType.MEDIA] //= 2
        return gains

    def resolve_blocus(self, attacker: Player, defender: Player):
        """Prevent one exchange (no-op in this simplified version)"""
        pass

    def resolve_destitution(self, attacker: Player, defender: Player):
        """Discard one Politique from defender"""
        if defender.influence[InfluenceType.POLITIQUE] > 0:
            defender.lose_influence(InfluenceType.POLITIQUE, 1)
            self.influence_reserve[InfluenceType.POLITIQUE] += 1

    def play_coup_bas_attack(self, attacker: Player, coup_type: CoupBasType, target: Player):
        """Play a coup bas attack card"""
        if not attacker.has_coup_bas(coup_type):
            return False

        if coup_type == CoupBasType.NATIONALISATION:
            self.resolve_nationalisation(attacker, target)
        elif coup_type == CoupBasType.REVOLTE:
            self.resolve_revolte(attacker, target)
        elif coup_type == CoupBasType.ESPIONNAGE:
            self.resolve_espionnage(attacker, target)
        elif coup_type == CoupBasType.CHANTAGE:
            self.resolve_chantage(attacker, target)
        elif coup_type == CoupBasType.FAKE_NEWS:
            self.resolve_fake_news(attacker, target)
        elif coup_type == CoupBasType.DESTITUTION:
            self.resolve_destitution(attacker, target)

        # Discard the card
        attacker.remove_coup_bas(coup_type)
        self._discard_coup_bas(coup_type)
        return True

    def execute_turn(self, player: Player) -> bool:
        """Execute a complete turn for a player"""
        # Check if skipped due to Fake News
        if player.skipped_next_turn:
            player.skipped_next_turn = False
            return False

        # Optionally play attacks before rolling (simplified: random 30% chance)
        if random.random() < 0.3 and player.coup_bas_hand:
            attack_cards = [c for c in player.coup_bas_hand
                          if c not in [CoupBasType.OPINION_PUBLIQUE, CoupBasType.DETOURNEMENT]]
            if attack_cards:
                attack_card = random.choice(attack_cards)
                target = random.choice([p for p in self.players if p.id != player.id])
                self.play_coup_bas_attack(player, attack_card, target)

        # Roll dice
        die1, die2 = self.roll_dice()
        gains = self.calculate_gains(player, die1, die2)

        # Apply Détournement from other players (simplified: skip for now)
        # Apply Droits de Douane from other players (simplified: skip for now)

        # Check for Opinion Publique
        if player.has_coup_bas(CoupBasType.OPINION_PUBLIQUE):
            # 50% chance to use it
            if random.random() < 0.5:
                gains = self.resolve_opinion_publique(player, gains)
                player.remove_coup_bas(CoupBasType.OPINION_PUBLIQUE)
                self._discard_coup_bas(CoupBasType.OPINION_PUBLIQUE)

        # Apply gains
        self.apply_gains(player, gains)

        player.turns_taken += 1

        # Check win condition
        if player.check_win_condition():
            return True

        return False

    def run_game(self, max_turns: int = 1000, verbose: bool = False) -> Player:
        """Run the game until someone wins"""
        turn_count = 0

        while not self.game_over and turn_count < max_turns:
            player = self.players[self.current_player_idx]

            if verbose and turn_count < 50:  # Limit verbose output
                print(f"\nTurn {turn_count + 1}: {player.name}")
                print(f"  Influence: {[(t.value, player.influence[t]) for t in InfluenceType]}")
                print(f"  Coup Bas: {len(player.coup_bas_hand)}/6")

            # Execute player's turn
            if self.execute_turn(player):
                self.winner = player
                self.game_over = True
                if verbose:
                    print(f"\n*** {player.name} WINS in {player.turns_taken} turns! ***")
                break

            # Next player
            self.current_player_idx = (self.current_player_idx + 1) % self.num_players
            turn_count += 1

        return self.winner

    def get_game_state(self) -> Dict:
        """Return current game state"""
        return {
            "turn": self.current_turn,
            "current_player": self.current_player_idx,
            "game_over": self.game_over,
            "winner": self.winner.name if self.winner else None,
            "players": [
                {
                    "name": p.name,
                    "mentor": p.mentor.name if p.mentor else None,
                    "influence": {t.value: p.influence[t] for t in InfluenceType},
                    "coup_bas_hand": len(p.coup_bas_hand),
                    "influence_types_owned": p.count_influence_types(),
                }
                for p in self.players
            ],
        }

# ============================================================================
# MAIN / TESTING
# ============================================================================

def main():
    """Run test games"""
    print("Autocracy Board Game Simulator - WITH COUP BAS EFFECTS")
    print("=" * 60)

    # Run a single game with details (limited output)
    print("\n[Single Game - Running (limited output)]\n")
    game = AutocracyGame(num_players=4, seed=42)
    winner = game.run_game(verbose=False)  # Disable verbose for speed

    if winner:
        print(f"\n{'='*60}")
        print(f"Winner: {winner.name}")
        print(f"Mentor: {winner.mentor.name}")
        print(f"Turns: {winner.turns_taken}")
        print(f"Coup Bas used: {len(game.coup_bas_discard)}")
        print(f"Final influence: {[(t.value, winner.influence[t]) for t in InfluenceType]}")

    # Run statistics
    print(f"\n{'='*60}")
    print("Running 100 games for statistics...")
    print(f"{'='*60}\n")

    winners_by_mentor = defaultdict(int)
    turns_to_win = []
    coup_bas_used_list = []

    for i in range(100):
        game = AutocracyGame(num_players=4)
        winner = game.run_game()
        if winner:
            winners_by_mentor[winner.mentor.name] += 1
            turns_to_win.append(winner.turns_taken)
            coup_bas_used_list.append(len(game.coup_bas_discard))

        if (i + 1) % 20 == 0:
            print(f"Completed {i + 1} games...")

    print(f"\n{'='*60}")
    print("STATISTICS SUMMARY")
    print(f"{'='*60}")

    if turns_to_win:
        avg_turns = sum(turns_to_win) / len(turns_to_win)
        avg_coup_bas = sum(coup_bas_used_list) / len(coup_bas_used_list)

        print(f"\nGame Duration:")
        print(f"  Average turns: {avg_turns:.1f}")
        print(f"  Min: {min(turns_to_win)}, Max: {max(turns_to_win)}")

        print(f"\nCoup Bas Usage:")
        print(f"  Average per game: {avg_coup_bas:.1f}")
        print(f"  Min: {min(coup_bas_used_list)}, Max: {max(coup_bas_used_list)}")

        print(f"\nWins by Mentor:")
        for mentor, wins in sorted(winners_by_mentor.items(), key=lambda x: -x[1]):
            win_pct = (wins / len(turns_to_win)) * 100
            print(f"  {mentor:25s} {wins:3d} wins ({win_pct:5.1f}%)")

if __name__ == "__main__":
    main()
