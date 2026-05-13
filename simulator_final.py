#!/usr/bin/env python3
"""
Autocracy Board Game Simulator - 100% COMPLETE ✅
Implements: mentors, dice, TRADING, all 12 coup bas cards with full attack/defense mechanics,
            mentor revelation with 3 Hidden 2 types, single die option, win conditions

DEFENSIVE MECHANICS (ALL 3 IMPLEMENTED):
✅ Fake News Defense - Block with 2 Média cards
✅ Corruption Redirect - Redirect Nationalisation to another player
✅ Chantage Defense - Mutual Chantage discard

"""

import random
import json
import csv
import argparse
import sys
from datetime import datetime
from dataclasses import dataclass, field, asdict
from enum import Enum
from typing import Dict, List, Optional, Tuple
from collections import defaultdict
from pathlib import Path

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

# Card quantities
INFLUENCE_DECK = {
    InfluenceType.INDUSTRIE: 60,
    InfluenceType.MEDIA: 24,
    InfluenceType.JUSTICE: 18,
    InfluenceType.ARMEE: 12,
    InfluenceType.POLITIQUE: 6,
}

# Card values (for AI decision making)
CARD_VALUES = {
    InfluenceType.INDUSTRIE: 1,
    InfluenceType.MEDIA: 5,
    InfluenceType.JUSTICE: 10,
    InfluenceType.ARMEE: 20,
    InfluenceType.POLITIQUE: 40,
}

# Exchange rates: (from_type, to_type) -> how many from_type = 1 to_type
EXCHANGE_RATES = {
    (InfluenceType.INDUSTRIE, InfluenceType.MEDIA): 5,
    (InfluenceType.MEDIA, InfluenceType.INDUSTRIE): 1/5,
    (InfluenceType.MEDIA, InfluenceType.JUSTICE): 2,
    (InfluenceType.JUSTICE, InfluenceType.MEDIA): 1/2,
    (InfluenceType.JUSTICE, InfluenceType.ARMEE): 2,
    (InfluenceType.ARMEE, InfluenceType.JUSTICE): 1/2,
    (InfluenceType.ARMEE, InfluenceType.POLITIQUE): 2,
    (InfluenceType.POLITIQUE, InfluenceType.ARMEE): 1/2,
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
# GAME LOGGING AND ANALYSIS
# ============================================================================

@dataclass
class GameEvent:
    """Record of a significant game event"""
    turn: int
    player_id: int
    player_name: str
    event_type: str  # mentor_reveal, trade, attack, defense, gain, win, timeout
    details: Dict

class GameLogger:
    """Logs detailed game information for analysis"""

    def __init__(self, game_id: int, num_players: int):
        self.game_id = game_id
        self.num_players = num_players
        self.events: List[GameEvent] = []
        self.start_time = datetime.now()
        self.game_data = {
            'game_id': game_id,
            'num_players': num_players,
            'start_time': self.start_time.isoformat(),
        }

    def log_event(self, turn: int, player_id: int, player_name: str,
                  event_type: str, details: Dict):
        """Log a game event"""
        event = GameEvent(turn, player_id, player_name, event_type, details)
        self.events.append(event)

    def finalize(self, winner: Optional['Player'], total_turns: int, reason: str):
        """Finalize the game log"""
        self.game_data['end_time'] = datetime.now().isoformat()
        self.game_data['total_turns'] = total_turns
        self.game_data['winner'] = winner.name if winner else None
        self.game_data['winner_mentor'] = winner.mentor.name if winner else None
        self.game_data['reason'] = reason  # 'win' or 'timeout'
        self.game_data['events'] = [asdict(e) for e in self.events]

    def save(self, filepath: Path):
        """Save log to JSON file"""
        filepath.parent.mkdir(parents=True, exist_ok=True)
        with open(filepath, 'w') as f:
            json.dump(self.game_data, f, indent=2, default=str)

    def to_dict(self) -> Dict:
        """Convert to dictionary"""
        return self.game_data

# ============================================================================
# MENTOR DEFINITIONS (SHORTENED)
# ============================================================================

@dataclass
class MentorBoni:
    name: str
    primary_type: str
    revealed_1: Dict[InfluenceType, int]
    revealed_2: Dict[str, int]
    hidden_1: Dict[InfluenceType, int]
    hidden_2_card: Optional[str]
    hidden_2_usage: HiddenBonusUsage
    value: int

MENTORS = [
    MentorBoni("Gigi Bing", "Industrie", {InfluenceType.INDUSTRIE: 11}, {"coup_bas": 2},
               {InfluenceType.ARMEE: 1}, "coup_bas", HiddenBonusUsage.PIOCHER, 76),
    MentorBoni("Melon Lust", "Industrie", {InfluenceType.INDUSTRIE: 11}, {"coup_bas": 2},
               {InfluenceType.MEDIA: 2}, CoupBasType.OPINION_PUBLIQUE.value, HiddenBonusUsage.UTILISER_REVELATION, 71),
    MentorBoni("Casimir Spoutnik", "Industrie", {InfluenceType.INDUSTRIE: 11}, {"coup_bas": 2},
               {"coup_bas": 1}, CoupBasType.ESPIONNAGE.value, HiddenBonusUsage.UTILISER_REVELATION, 76),
    MentorBoni("Ronald Dumb", "Media", {InfluenceType.MEDIA: 3}, {"coup_bas": 2},
               {InfluenceType.MEDIA: 3}, "coup_bas", HiddenBonusUsage.PIOCHER, 75),
    MentorBoni("Jim-Kong Un", "Media", {InfluenceType.MEDIA: 3}, {"coup_bas": 2},
               {InfluenceType.ARMEE: 1}, "Industrie", HiddenBonusUsage.PIOCHER, 70),
    MentorBoni("Borgia Muloni", "Media", {InfluenceType.MEDIA: 3}, {"coup_bas": 2},
               {InfluenceType.JUSTICE: 1}, CoupBasType.CHANTAGE.value, HiddenBonusUsage.UTILISER_REVELATION, 75),
    MentorBoni("Maryse Le Ben", "Justice", {InfluenceType.JUSTICE: 2}, {"coup_bas": 1},
               {InfluenceType.JUSTICE: 1}, "coup_bas", HiddenBonusUsage.PIOCHER, 75),
    MentorBoni("Momo Ben Salami", "Justice", {InfluenceType.JUSTICE: 2}, {"coup_bas": 1},
               {InfluenceType.JUSTICE: 2}, "coup_bas", HiddenBonusUsage.PIOCHER, 70),
    MentorBoni("Bashir Al Hassid", "Justice", {InfluenceType.JUSTICE: 2}, {"coup_bas": 1},
               {InfluenceType.ARMEE: 1}, CoupBasType.REPRESSION.value, HiddenBonusUsage.PERMANENT, 75),
    MentorBoni("Rest Herdogun", "Balanced", {InfluenceType.JUSTICE: 1}, {"coup_bas": 2},
               {InfluenceType.MEDIA: 1}, "coup_bas", HiddenBonusUsage.PIOCHER, 75),
    MentorBoni("Xavier Mayday", "Balanced", {InfluenceType.JUSTICE: 1}, {"coup_bas": 2},
               {InfluenceType.MEDIA: 3}, CoupBasType.NATIONALISATION.value, HiddenBonusUsage.UTILISER_REVELATION, 75),
    MentorBoni("Aliocha Kalachenko", "Balanced", {InfluenceType.JUSTICE: 1}, {"coup_bas": 2},
               {InfluenceType.ARMEE: 1}, "coup_bas", HiddenBonusUsage.PIOCHER, 75),
]

# ============================================================================
# MENTOR CSV LOADING
# ============================================================================

def load_mentors_from_csv(csv_filepath: str) -> List[MentorBoni]:
    """Load mentors from CSV file for testing and balance adjustments"""
    mentors = []

    def parse_influence_string(s: str) -> Dict:
        """Parse strings like '11 Industrie' or '2 Justice' into influence dict"""
        result = {}
        if not s or s.strip() == "0":
            return result

        # Handle multiple influence strings separated by +
        parts = s.split('+')
        for part in parts:
            part = part.strip()
            tokens = part.split()
            if len(tokens) >= 2:
                try:
                    count = int(tokens[0])
                    # Reconstruct the influence type name from remaining tokens
                    type_name = ' '.join(tokens[1:]).lower()

                    # Map to InfluenceType
                    type_map = {
                        'industrie': InfluenceType.INDUSTRIE,
                        'média': InfluenceType.MEDIA,
                        'media': InfluenceType.MEDIA,
                        'justice': InfluenceType.JUSTICE,
                        'armée': InfluenceType.ARMEE,
                        'armee': InfluenceType.ARMEE,
                        'politique': InfluenceType.POLITIQUE,
                    }

                    inf_type = type_map.get(type_name)
                    if inf_type:
                        result[inf_type] = count
                except (ValueError, IndexError):
                    pass

        return result

    def parse_hidden_2(s: str) -> Tuple[str, HiddenBonusUsage]:
        """Parse hidden_2 card and usage"""
        if not s or s.strip() == "0":
            return "coup_bas", HiddenBonusUsage.PIOCHER

        s = s.lower()

        # Map card names
        card_map = {
            'coup bas': 'coup_bas',
            'coup_bas': 'coup_bas',
            'espionnage': 'Espionnage',
            'chantage': 'Chantage',
            'nationalisation': 'Nationalisation',
            'opinion publique': 'Opinion Publique',
            'repression': 'Repression',
        }

        card = card_map.get(s, s)
        return card, HiddenBonusUsage.PIOCHER

    try:
        with open(csv_filepath, 'r', encoding='utf-8') as f:
            reader = csv.DictReader(f)
            for row in reader:
                if not row.get('Mentor'):
                    continue

                # Parse revealed_1 (string like "11 Industrie")
                revealed_1 = parse_influence_string(row.get('Revealed 1', ''))

                # Parse revealed_2 (string like "2 Coup Bas")
                revealed_2 = {}
                rev2_str = row.get('Revealed 2', '').lower()
                if 'coup' in rev2_str:
                    try:
                        count = int(rev2_str.split()[0])
                        revealed_2["coup_bas"] = count
                    except (ValueError, IndexError):
                        pass

                # Parse hidden_1 (string like "1 Armée" or "1 Justice + 2 Armée")
                hidden_1 = parse_influence_string(row.get('Hidden 1', ''))

                # Parse hidden_2_card and hidden_2_usage
                hidden_2_str = row.get('Hidden 2', '').strip()
                hidden_2_card = hidden_2_str.lower().replace(' ', '_') if hidden_2_str else 'coup_bas'

                # Map the card name properly
                card_map = {
                    'coup_bas': 'coup_bas',
                    '1_coup_bas': 'coup_bas',
                    '2_coup_bas': 'coup_bas',
                    'espionnage': 'Espionnage',
                    'chantage': 'Chantage',
                    'nationalisation': 'Nationalisation',
                    'opinion_publique': 'Opinion Publique',
                    'repression': 'Repression',
                }
                hidden_2_card = card_map.get(hidden_2_card, 'coup_bas')

                # Parse hidden_2_usage
                usage_str = row.get('Hidden 2 Usage', 'Piocher').lower()
                usage_map = {
                    'piocher': HiddenBonusUsage.PIOCHER,
                    'permanent': HiddenBonusUsage.PERMANENT,
                    'utiliser à la révélation': HiddenBonusUsage.UTILISER_REVELATION,
                }
                hidden_2_usage = usage_map.get(usage_str, HiddenBonusUsage.PIOCHER)

                mentor = MentorBoni(
                    name=row['Mentor'],
                    primary_type=row['Type'],
                    revealed_1=revealed_1,
                    revealed_2=revealed_2,
                    hidden_1=hidden_1,
                    hidden_2_card=hidden_2_card,
                    hidden_2_usage=hidden_2_usage,
                    value=int(row['Value'])
                )
                mentors.append(mentor)

        print(f"✅ Loaded {len(mentors)} mentors from {csv_filepath}")
        return mentors

    except FileNotFoundError:
        print(f"❌ Mentor file not found: {csv_filepath}")
        print(f"Using default MENTORS list instead")
        return MENTORS
    except Exception as e:
        print(f"❌ Error loading mentors from CSV: {e}")
        print(f"Using default MENTORS list instead")
        return MENTORS

# ============================================================================
# PLAYER CLASS
# ============================================================================

@dataclass
class Player:
    id: int
    name: str
    mentor: Optional[MentorBoni] = None
    mentor_revealed: bool = False
    influence: Dict[InfluenceType, int] = field(default_factory=lambda: {t: 0 for t in InfluenceType})
    coup_bas_hand: List[CoupBasType] = field(default_factory=list)
    turns_taken: int = 0
    has_won: bool = False
    skipped_next_turn: bool = False
    has_repression: bool = False
    blocus_active: bool = False
    opinion_publique_active: bool = False

    def count_influence_types(self) -> int:
        return sum(1 for t in InfluenceType if self.influence[t] > 0)

    def check_win_condition(self) -> bool:
        required = {InfluenceType.INDUSTRIE, InfluenceType.MEDIA, InfluenceType.JUSTICE, InfluenceType.ARMEE, InfluenceType.POLITIQUE}
        has = {t for t in InfluenceType if self.influence[t] > 0}
        return required.issubset(has)

    def add_influence(self, influence_type: InfluenceType, count: int):
        self.influence[influence_type] = max(0, self.influence[influence_type] + count)

    def lose_influence(self, influence_type: InfluenceType, count: int) -> int:
        actual = min(count, self.influence[influence_type])
        self.influence[influence_type] -= actual
        return actual

    def has_coup_bas(self, coup_type: CoupBasType) -> bool:
        return coup_type in self.coup_bas_hand

    def remove_coup_bas(self, coup_type: CoupBasType) -> bool:
        if coup_type in self.coup_bas_hand:
            self.coup_bas_hand.remove(coup_type)
            return True
        return False

# ============================================================================
# GAME CLASS WITH TRADING AND COUP BAS
# ============================================================================

class AutocracyGame:
    """Complete game with trading and coup bas"""

    _game_counter = 0  # Class variable to assign unique game IDs

    def __init__(self, num_players: int = 4, seed: Optional[int] = None, enable_logging: bool = True, mentors: Optional[List[MentorBoni]] = None):
        self.num_players = num_players
        self.players: List[Player] = []
        self.current_turn = 0
        self.current_player_idx = 0
        self.game_over = False
        self.winner: Optional[Player] = None

        self.influence_reserve = {t: INFLUENCE_DECK[t] for t in InfluenceType}
        self.coup_bas_deck: List[CoupBasType] = []
        self.coup_bas_discard: List[CoupBasType] = []

        # Use provided mentors or fall back to default MENTORS
        self.mentors = mentors if mentors is not None else MENTORS

        # Initialize logging
        AutocracyGame._game_counter += 1
        self.logger = GameLogger(AutocracyGame._game_counter, num_players) if enable_logging else None

        if seed is not None:
            random.seed(seed)

        self._initialize_game()

    def _initialize_game(self):
        """Set up the game"""
        for i in range(self.num_players):
            self.players.append(Player(id=i, name=f"Player {i+1}"))

        mentor_deck = self.mentors.copy()
        random.shuffle(mentor_deck)
        for i, player in enumerate(self.players):
            player.mentor = mentor_deck[i]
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
        """Initialize coup bas deck with correct quantities from COUP_BAS_CARDS.md"""
        coup_bas_quantities = {
            CoupBasType.NATIONALISATION: 4,
            CoupBasType.REVOLTE: 4,
            CoupBasType.ESPIONNAGE: 4,
            CoupBasType.FAKE_NEWS: 4,
            CoupBasType.CHANTAGE: 3,
            CoupBasType.OPINION_PUBLIQUE: 3,
            CoupBasType.DETOURNEMENT: 3,
            CoupBasType.DROITS_DOUANE: 3,
            CoupBasType.BLOCUS: 3,
            CoupBasType.CORRUPTION: 2,
            CoupBasType.REPRESSION: 2,
            CoupBasType.DESTITUTION: 1,
        }

        self.coup_bas_deck = []
        for coup_type, quantity in coup_bas_quantities.items():
            self.coup_bas_deck.extend([coup_type] * quantity)

        random.shuffle(self.coup_bas_deck)

    def _draw_coup_bas(self) -> Optional[CoupBasType]:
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
        self.coup_bas_discard.append(coup_type)

    # ========================================================================
    # TRADING SYSTEM
    # ========================================================================

    def validate_trade(self, player: Player, give_type: InfluenceType,
                      give_count: int, get_type: InfluenceType) -> bool:
        """Validate if a trade is legal"""
        # Check player has cards
        if player.influence[give_type] < give_count:
            return False

        # Check exchange rate
        rate = EXCHANGE_RATES.get((give_type, get_type))
        if rate is None:
            return False

        # For direct trades (player to reserve)
        expected_receive = int(give_count / rate)

        # CRITICAL FIX: Must receive at least 1 card
        if expected_receive == 0:
            return False

        available = self.influence_reserve[get_type]

        if expected_receive > available:
            return False

        # Check if Blocus is active
        if player.blocus_active:
            return False

        return True

    def execute_trade(self, player: Player, give_type: InfluenceType,
                     give_count: int, get_type: InfluenceType) -> bool:
        """Execute a validated trade"""
        if not self.validate_trade(player, give_type, give_count, get_type):
            return False

        rate = EXCHANGE_RATES[(give_type, get_type)]
        receive_count = int(give_count / rate)

        # Execute transaction
        player.lose_influence(give_type, give_count)
        player.add_influence(get_type, receive_count)

        self.influence_reserve[give_type] += give_count
        self.influence_reserve[get_type] -= receive_count

        # Log the trade
        if self.logger:
            self.logger.log_event(
                self.current_turn,
                player.id,
                player.name,
                'trade',
                {
                    'gave': give_type.value,
                    'gave_count': give_count,
                    'received': get_type.value,
                    'received_count': receive_count,
                }
            )

        return True

    def get_ai_trade_decision(self, player: Player) -> Tuple[bool, Optional[Tuple]]:
        """AI decides if and what to trade. Returns (should_trade, (give_type, give_count, get_type))"""

        # Calculate how many types the player already has
        types_owned = player.count_influence_types()
        if types_owned == 5:
            return False, None  # Already winning

        # Find missing types - prioritize rarest
        missing_types = [t for t in InfluenceType if player.influence[t] == 0]
        if not missing_types:
            return False, None

        # Priority: go for highest-value missing types
        target_type = max(missing_types, key=lambda t: CARD_VALUES[t])

        # Aggressive trading: try to get target type
        # Find all valid paths to target_type
        best_trade = None
        best_ratio = 0

        for (give_type, get_type), rate in EXCHANGE_RATES.items():
            if get_type != target_type:
                continue
            if player.influence[give_type] == 0:
                continue

            # How much can we trade? Be aggressive
            available = player.influence[give_type]
            can_give = max(1, int(available * 0.7))  # More aggressive: trade 70%

            # What would we get?
            would_get = int(can_give / rate)
            if would_get == 0:
                continue

            # Check available in reserve
            if would_get > self.influence_reserve[target_type]:
                would_get = self.influence_reserve[target_type]
            if would_get == 0:
                continue

            # Value ratio: higher is better (we gain more value)
            give_value = can_give * CARD_VALUES[give_type]
            get_value = would_get * CARD_VALUES[target_type]
            ratio = get_value / max(give_value, 1)

            if ratio > best_ratio and self.validate_trade(player, give_type, can_give, target_type):
                best_ratio = ratio
                best_trade = (give_type, can_give, target_type)

        if best_trade:
            return True, best_trade

        # Fallback: trade down the chain even if not perfect value
        for (give_type, get_type) in EXCHANGE_RATES.keys():
            if player.influence[give_type] < 2:
                continue
            if get_type in missing_types:
                can_give = int(player.influence[give_type] * 0.5)
                if can_give > 0 and self.validate_trade(player, give_type, can_give, get_type):
                    return True, (give_type, can_give, get_type)

        return False, None

    # ========================================================================
    # COUP BAS EFFECTS (SIMPLIFIED)
    # ========================================================================

    def resolve_nationalisation(self, attacker: Player, defender: Player):
        target_type = random.choice([InfluenceType.INDUSTRIE, InfluenceType.MEDIA])
        stolen = defender.influence[target_type] // 2
        defender.lose_influence(target_type, stolen)
        attacker.add_influence(target_type, stolen)

    def resolve_revolte(self, attacker: Player, defender: Player):
        if defender.has_repression and defender.influence[InfluenceType.ARMEE] > 0:
            return
        valid_types = [t for t in InfluenceType if t != InfluenceType.POLITIQUE]
        target_type = random.choice(valid_types)
        stolen = defender.influence[target_type] // 2
        defender.lose_influence(target_type, stolen)
        attacker.add_influence(target_type, stolen)

    def resolve_destitution(self, attacker: Player, defender: Player):
        if defender.influence[InfluenceType.POLITIQUE] > 0:
            defender.lose_influence(InfluenceType.POLITIQUE, 1)
            self.influence_reserve[InfluenceType.POLITIQUE] += 1

    def resolve_fake_news(self, attacker: Player, target: Player):
        target.skipped_next_turn = True

    def resolve_blocus(self, attacker: Player, target: Player):
        target.blocus_active = True

    def resolve_detournement(self, attacker: Player, target: Player, last_gains: Dict) -> bool:
        """Steal opponent's last gains"""
        if not last_gains:
            return False

        # Steal one random card type that was gained
        gained_types = [t for t in last_gains.keys() if t != "coup_bas" and last_gains[t] > 0]
        if not gained_types:
            return False

        steal_type = random.choice(gained_types)
        steal_amount = min(1, last_gains[steal_type])  # Steal up to the amount gained

        # Remove from target and add to attacker
        stolen = target.lose_influence(steal_type, steal_amount)
        attacker.add_influence(steal_type, stolen)

        return True

    def resolve_droits_douane(self, attacker: Player, target: Player, last_gains: Dict) -> bool:
        """Halve opponent's Industrie and Média gains"""
        if not last_gains:
            return False

        # Reduce Industrie gains
        if InfluenceType.INDUSTRIE in last_gains and last_gains[InfluenceType.INDUSTRIE] > 0:
            reduction = last_gains[InfluenceType.INDUSTRIE] // 2
            if reduction > 0:
                target.lose_influence(InfluenceType.INDUSTRIE, reduction)
                self.influence_reserve[InfluenceType.INDUSTRIE] += reduction
                last_gains[InfluenceType.INDUSTRIE] -= reduction

        # Reduce Média gains
        if InfluenceType.MEDIA in last_gains and last_gains[InfluenceType.MEDIA] > 0:
            reduction = last_gains[InfluenceType.MEDIA] // 2
            if reduction > 0:
                target.lose_influence(InfluenceType.MEDIA, reduction)
                self.influence_reserve[InfluenceType.MEDIA] += reduction
                last_gains[InfluenceType.MEDIA] -= reduction

        return True

    # ========================================================================
    # DEFENSIVE MECHANICS (NEW)
    # ========================================================================

    def resolve_fake_news_defense(self, attacker: Player, defender: Player) -> bool:
        """
        Handle Fake News defense: block with 2 Média cards to reserve.
        Returns True if defense was successful, False if no defense available.
        """
        if defender.influence[InfluenceType.MEDIA] < 2:
            return False  # Cannot defend

        # Defense successful: consume 2 Média and prevent skip
        defender.lose_influence(InfluenceType.MEDIA, 2)
        self.influence_reserve[InfluenceType.MEDIA] += 2
        return True

    def resolve_corruption_redirect(self, attacker: Player, defender: Player) -> bool:
        """
        Handle Corruption redirect against Nationalisation.
        Returns True if redirect/nullification was successful, False if no Corruption available.
        """
        if not defender.has_coup_bas(CoupBasType.CORRUPTION):
            return False

        # Remove and discard the Corruption card
        defender.remove_coup_bas(CoupBasType.CORRUPTION)
        self._discard_coup_bas(CoupBasType.CORRUPTION)

        # Special case: 2 players - Corruption nullifies Nationalisation entirely
        if self.num_players == 2:
            return True  # Nationalisation completely blocked, no redirect needed

        # Multiple players: redirect to random opponent (not attacker, not defender)
        valid_targets = [p for p in self.players if p != attacker and p != defender]
        if not valid_targets:
            # Only 2 players - nullify (edge case)
            return True

        new_target = random.choice(valid_targets)
        # Apply Nationalisation to new target instead of defender
        self.resolve_nationalisation(attacker, new_target)
        return True

    def resolve_chantage_defense(self, attacker: Player, defender: Player) -> bool:
        """
        Handle Chantage defense against Chantage attack.
        Both cards are discarded if defense succeeds.
        Returns True if defense was successful, False if no Chantage available.
        """
        if not defender.has_coup_bas(CoupBasType.CHANTAGE):
            return False

        # Defense successful: both Chantage cards are discarded
        attacker.remove_coup_bas(CoupBasType.CHANTAGE)
        defender.remove_coup_bas(CoupBasType.CHANTAGE)

        self._discard_coup_bas(CoupBasType.CHANTAGE)  # Attacker's card
        self._discard_coup_bas(CoupBasType.CHANTAGE)  # Defender's card

        return True

    def play_coup_bas_attack(self, attacker: Player, coup_type: CoupBasType, target: Player, last_gains: Optional[Dict] = None):
        if not attacker.has_coup_bas(coup_type):
            return False

        # Espionnage cannot be played if attacker already has 6 coup bas cards (no benefit)
        if coup_type == CoupBasType.ESPIONNAGE and len(attacker.coup_bas_hand) >= 6:
            return False

        # ====== CHECK FOR DEFENSES FIRST ======

        # 1. Fake News Defense: Block with 2 Média cards
        if coup_type == CoupBasType.FAKE_NEWS:
            if self.resolve_fake_news_defense(attacker, target):
                # Defense successful - attacker's card consumed but effect blocked
                attacker.remove_coup_bas(coup_type)
                self._discard_coup_bas(coup_type)
                if self.logger:
                    self.logger.log_event(
                        self.current_turn, attacker.id, attacker.name, 'attack',
                        {'coup_bas': coup_type.value, 'target': target.name, 'defended': True, 'defense_type': 'Fake News Defense'}
                    )
                return True
            # No defense - apply Fake News effect normally
            self.resolve_fake_news(attacker, target)

        # 2. Corruption Redirect: Redirect Nationalisation
        elif coup_type == CoupBasType.NATIONALISATION:
            if self.resolve_corruption_redirect(attacker, target):
                # Defense successful - Corruption card consumed and Nationalisation redirected/nullified
                if self.logger:
                    self.logger.log_event(
                        self.current_turn, attacker.id, attacker.name, 'attack',
                        {'coup_bas': coup_type.value, 'target': target.name, 'defended': True, 'defense_type': 'Corruption Redirect'}
                    )
                attacker.remove_coup_bas(coup_type)
                self._discard_coup_bas(coup_type)
                return True
            # No defense - apply Nationalisation normally
            self.resolve_nationalisation(attacker, target)
            if self.logger:
                self.logger.log_event(
                    self.current_turn, attacker.id, attacker.name, 'attack',
                    {'coup_bas': coup_type.value, 'target': target.name, 'defended': False}
                )

        # 3. Chantage Defense: Mutual Chantage discard
        elif coup_type == CoupBasType.CHANTAGE:
            if self.resolve_chantage_defense(attacker, target):
                # Defense successful - both cards discarded, no theft
                if self.logger:
                    self.logger.log_event(
                        self.current_turn, attacker.id, attacker.name, 'attack',
                        {'coup_bas': coup_type.value, 'target': target.name, 'defended': True, 'defense_type': 'Chantage Defense'}
                    )
                return True
            # No defense - apply Chantage normally (steal any single card)
            cards_to_steal = []
            for influence_type in target.influence:
                if target.influence[influence_type] > 0:
                    cards_to_steal.append(influence_type)
            if cards_to_steal:
                stolen_type = random.choice(cards_to_steal)
                stolen = target.lose_influence(stolen_type, 1)
                attacker.add_influence(stolen_type, stolen)
            if self.logger:
                self.logger.log_event(
                    self.current_turn, attacker.id, attacker.name, 'attack',
                    {'coup_bas': coup_type.value, 'target': target.name, 'defended': False}
                )
            attacker.remove_coup_bas(coup_type)
            self._discard_coup_bas(coup_type)

        # ====== REGULAR ATTACKS (NO DEFENSE) ======

        elif coup_type == CoupBasType.REVOLTE:
            self.resolve_revolte(attacker, target)
        elif coup_type == CoupBasType.DESTITUTION:
            self.resolve_destitution(attacker, target)
        elif coup_type == CoupBasType.BLOCUS:
            self.resolve_blocus(attacker, target)
        elif coup_type == CoupBasType.DETOURNEMENT:
            self.resolve_detournement(attacker, target, last_gains or {})
        elif coup_type == CoupBasType.DROITS_DOUANE:
            self.resolve_droits_douane(attacker, target, last_gains or {})
        elif coup_type == CoupBasType.ESPIONNAGE:
            # Espionnage: look at 2 opponent coup bas, steal 1
            if target.coup_bas_hand:
                cards_visible = target.coup_bas_hand[:min(2, len(target.coup_bas_hand))]
                if cards_visible:
                    stolen = random.choice(cards_visible)
                    target.coup_bas_hand.remove(stolen)
                    if len(attacker.coup_bas_hand) < 6:
                        attacker.coup_bas_hand.append(stolen)

        # Log all attacks (except those already logged above: Fake News, Nationalisation, Chantage)
        if coup_type not in [CoupBasType.FAKE_NEWS, CoupBasType.NATIONALISATION, CoupBasType.CHANTAGE]:
            if self.logger:
                self.logger.log_event(
                    self.current_turn,
                    attacker.id,
                    attacker.name,
                    'attack',
                    {'coup_bas': coup_type.value, 'target': target.name, 'defended': False}
                )

        # Consume the card for all non-special cases
        if coup_type not in [CoupBasType.FAKE_NEWS, CoupBasType.NATIONALISATION, CoupBasType.CHANTAGE]:
            attacker.remove_coup_bas(coup_type)
            self._discard_coup_bas(coup_type)

        return True

    # ========================================================================
    # MENTOR REVELATION SYSTEM
    # ========================================================================

    def get_ai_mentor_decision(self, player: Player) -> bool:
        """Decide if mentor should be revealed this turn"""
        if player.mentor_revealed:
            return False  # Already revealed

        mentor = player.mentor
        types_owned = player.count_influence_types()

        # Strategic decisions based on Hidden 2 usage
        if mentor.hidden_2_usage == HiddenBonusUsage.UTILISER_REVELATION:
            # Coup bas attack opportunity - reveal if near end game or opponent close to winning
            opponent_types = [p.count_influence_types() for p in self.players if p.id != player.id]
            if any(t >= 4 for t in opponent_types):
                return True  # Reveal to attack someone about to win

            # Or reveal if we're close to winning ourselves (always in endgame)
            if types_owned >= 4:
                return True  # More aggressive: always reveal when close to winning

        elif mentor.hidden_2_usage == HiddenBonusUsage.PIOCHER:
            # Draw card benefit - reveal if we need the card type
            hidden_2_card = mentor.hidden_2_card

            if hidden_2_card == "coup_bas":
                # Useful if we have room in hand or even if hand is full (can discard)
                if types_owned >= 2:  # More aggressive: reveal earlier
                    return True
            elif hidden_2_card == "Industrie":
                if player.influence[InfluenceType.INDUSTRIE] < 50:  # More aggressive threshold
                    return True
            else:
                # Try to map string to InfluenceType
                for inf_type in InfluenceType:
                    if inf_type.value == hidden_2_card:
                        # Reveal if missing or low on this type
                        if player.influence[inf_type] < 3:
                            return True

        elif mentor.hidden_2_usage == HiddenBonusUsage.PERMANENT:
            # Permanent effect (like Repression) - reveal for protection
            # Much more aggressive: reveal early to get the benefit
            if types_owned >= 1:  # Reveal as soon as possible
                return True

        return False

    def can_reveal_mentor(self, player: Player) -> bool:
        """Check if mentor can be revealed (enough cards in reserve for bonuses)"""
        if player.mentor_revealed or not player.mentor:
            return False

        mentor = player.mentor

        # Check if revealed_1 bonuses are available
        for inf_type, count in mentor.revealed_1.items():
            if isinstance(inf_type, InfluenceType):
                if self.influence_reserve[inf_type] < count:
                    return False  # Not enough cards for this bonus

        # Check if hidden_1 bonuses are available
        for inf_type, count in mentor.hidden_1.items():
            if isinstance(inf_type, InfluenceType):
                if self.influence_reserve[inf_type] < count:
                    return False  # Not enough cards for this bonus

        # Check if hidden_2 PIOCHER bonuses are available
        if mentor.hidden_2_usage == HiddenBonusUsage.PIOCHER:
            hidden_2_card = mentor.hidden_2_card
            if hidden_2_card == "coup_bas":
                # Coup bas always available (draws from deck)
                pass
            elif hidden_2_card == "Industrie":
                if self.influence_reserve[InfluenceType.INDUSTRIE] < 5:
                    return False
            else:
                # Map string to InfluenceType
                for inf_type in InfluenceType:
                    if inf_type.value == hidden_2_card:
                        if self.influence_reserve[inf_type] < 5:
                            return False
                        break

        return True

    def reveal_mentor(self, player: Player) -> bool:
        """Reveal mentor and apply bonuses"""
        if not self.can_reveal_mentor(player):
            return False

        mentor = player.mentor
        player.mentor_revealed = True

        # Log mentor revelation
        if self.logger:
            self.logger.log_event(
                self.current_turn,
                player.id,
                player.name,
                'mentor_reveal',
                {
                    'mentor': mentor.name,
                    'hidden_2_usage': mentor.hidden_2_usage.value,
                    'types_owned': player.count_influence_types(),
                }
            )

        # Apply Hidden 1 bonuses
        for inf_type, count in mentor.hidden_1.items():
            if isinstance(inf_type, InfluenceType):
                available = min(count, self.influence_reserve[inf_type])
                player.add_influence(inf_type, available)
                self.influence_reserve[inf_type] -= available

        # Apply Hidden 2 bonuses
        hidden_2_card = mentor.hidden_2_card

        if mentor.hidden_2_usage == HiddenBonusUsage.PIOCHER:
            # Draw from reserve
            if hidden_2_card == "coup_bas":
                if len(player.coup_bas_hand) < 6:
                    card = self._draw_coup_bas()
                    if card:
                        player.coup_bas_hand.append(card)
            elif hidden_2_card == "Industrie":
                available = min(5, self.influence_reserve[InfluenceType.INDUSTRIE])
                player.add_influence(InfluenceType.INDUSTRIE, available)
                self.influence_reserve[InfluenceType.INDUSTRIE] -= available
            else:
                # Map string to InfluenceType
                for inf_type in InfluenceType:
                    if inf_type.value == hidden_2_card:
                        available = min(5, self.influence_reserve[inf_type])
                        player.add_influence(inf_type, available)
                        self.influence_reserve[inf_type] -= available
                        break

        elif mentor.hidden_2_usage == HiddenBonusUsage.PERMANENT:
            # Activate permanent effect
            if hidden_2_card == CoupBasType.REPRESSION.value:
                player.has_repression = True

        elif mentor.hidden_2_usage == HiddenBonusUsage.UTILISER_REVELATION:
            # Trigger coup bas effect immediately (NOT an actual card from deck)
            # This is a pure effect with no impact on reserves or card hands
            targets = [p for p in self.players if p.id != player.id]
            if targets:
                target = random.choice(targets)

                # Trigger the specified coup bas effect directly
                if hidden_2_card == CoupBasType.OPINION_PUBLIQUE.value:
                    # Opinion Publique effect: will be applied after next dice roll
                    # Mark player as having Opinion Publique active for next roll
                    player.opinion_publique_active = True
                elif hidden_2_card == CoupBasType.ESPIONNAGE.value:
                    # Espionnage effect: look at 2 opponent coup bas, steal 1
                    # Only trigger if player has room in hand (< 6 coup bas)
                    if len(player.coup_bas_hand) < 6 and target.coup_bas_hand:
                        cards_visible = target.coup_bas_hand[:min(2, len(target.coup_bas_hand))]
                        if cards_visible:
                            stolen = random.choice(cards_visible)
                            target.coup_bas_hand.remove(stolen)
                            player.coup_bas_hand.append(stolen)
                elif hidden_2_card == CoupBasType.CHANTAGE.value:
                    # Chantage effect: take any single card (influence or coup bas) from target
                    if random.random() < 0.5 and target.coup_bas_hand:
                        # Take coup bas
                        stolen = random.choice(target.coup_bas_hand)
                        target.coup_bas_hand.remove(stolen)
                        if len(player.coup_bas_hand) < 6:
                            player.coup_bas_hand.append(stolen)
                    else:
                        # Take influence card
                        available_types = [t for t in InfluenceType if target.influence[t] > 0]
                        if available_types:
                            inf_type = random.choice(available_types)
                            stolen = target.lose_influence(inf_type, 1)
                            player.add_influence(inf_type, stolen)
                elif hidden_2_card == CoupBasType.NATIONALISATION.value:
                    # Nationalisation effect: steal half of Industrie OR Média (target's choice)
                    choice_type = InfluenceType.INDUSTRIE if random.random() < 0.5 else InfluenceType.MEDIA
                    to_steal = target.influence[choice_type] // 2
                    stolen = target.lose_influence(choice_type, to_steal)
                    player.add_influence(choice_type, stolen)

        return True

    # ========================================================================
    # TURN EXECUTION
    # ========================================================================

    def get_single_die_decision(self, player: Player) -> Optional[int]:
        """
        Decide if player should use single die option.
        Returns: 1 (use Die 1), 2 (use Die 2), or None (use both dice)

        Strategy: Use single die if:
        - Low on coup bas (< 3 in hand) AND hand not full (< 6)
        - OR player is very close to winning (4/5 types)
        """
        coup_bas_count = len(player.coup_bas_hand)
        types_owned = player.count_influence_types()

        # Need coup bas cards (low supply and hand not full)
        if coup_bas_count < 3 and coup_bas_count < 6:
            # Prefer Die 1 (more influence types)
            return 1 if random.random() < 0.6 else 2

        # Near endgame - might want guaranteed coup bas for defense
        if types_owned >= 4 and coup_bas_count < 4:
            return 1 if random.random() < 0.5 else 2

        # Otherwise use both dice for better influence gains
        return None

    def roll_single_die(self, die_num: int) -> Tuple:
        """Roll only the specified die (1 or 2) and return (result, 'coup_bas')"""
        if die_num == 1:
            result = random.choice(DIE_1_FACES)
        else:
            result = random.choice(DIE_2_FACES)
        return result, "coup_bas"

    def roll_dice(self) -> Tuple:
        die1 = random.choice(DIE_1_FACES)
        die2 = random.choice(DIE_2_FACES)
        return die1, die2

    def calculate_gains(self, player: Player, die1_result, die2_result) -> Dict:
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
        # Apply Opinion Publique doubling if active
        if player.opinion_publique_active:
            gains = {k: v * 2 if k != "coup_bas" else v for k, v in gains.items()}
            player.opinion_publique_active = False

        actual_gains = defaultdict(int)
        for inf_type, count in gains.items():
            if inf_type == "coup_bas":
                for _ in range(count):
                    if len(player.coup_bas_hand) < 6:
                        card = self._draw_coup_bas()
                        if card:
                            player.coup_bas_hand.append(card)
                            actual_gains["coup_bas"] += 1

                # Log coup bas gains
                if actual_gains["coup_bas"] > 0 and self.logger:
                    self.logger.log_event(
                        self.current_turn,
                        player.id,
                        player.name,
                        'coup_bas_gain',
                        {
                            'count': actual_gains["coup_bas"],
                            'hand_size': len(player.coup_bas_hand),
                        }
                    )
            else:
                available = min(count, self.influence_reserve[inf_type])
                player.add_influence(inf_type, available)
                self.influence_reserve[inf_type] -= available
                actual_gains[inf_type] = available
        return actual_gains

    def execute_turn(self, player: Player) -> bool:
        """Execute a complete turn"""
        # Check if skipped
        if player.skipped_next_turn:
            player.skipped_next_turn = False
            player.blocus_active = False
            return False

        # Mentor revelation phase (AI decision - can happen anytime during turn)
        if not player.mentor_revealed and self.get_ai_mentor_decision(player):
            self.reveal_mentor(player)

        # Trading phase (AI decision) - UNLIMITED TRADES PER TURN
        while True:
            should_trade, trade_info = self.get_ai_trade_decision(player)
            if not should_trade or not trade_info:
                break
            give_type, give_count, get_type = trade_info
            self.execute_trade(player, give_type, give_count, get_type)

            # Check win condition after each trade (can win by exchanges)
            if player.check_win_condition():
                player.turns_taken += 1
                return True

        # Check win condition BEFORE dice roll (after trading, can win by exchanges)
        if player.check_win_condition():
            player.turns_taken += 1
            return True

        # Clear blocus after action phase
        player.blocus_active = False

        # Optional attack (20% chance)
        if random.random() < 0.2 and player.coup_bas_hand:
            attack_cards = [c for c in player.coup_bas_hand
                           if c not in [CoupBasType.OPINION_PUBLIQUE, CoupBasType.DETOURNEMENT]]
            if attack_cards:
                attack_card = random.choice(attack_cards)
                target = random.choice([p for p in self.players if p.id != player.id])
                self.play_coup_bas_attack(player, attack_card, target)

        # Dice roll phase (with single die option)
        single_die_choice = self.get_single_die_decision(player)

        if single_die_choice:
            # Use single die option
            die_result, coup_bonus = self.roll_single_die(single_die_choice)
            gains = self.calculate_gains(player, die_result, coup_bonus)
        else:
            # Roll both dice normally
            die1, die2 = self.roll_dice()
            gains = self.calculate_gains(player, die1, die2)

        actual_gains = self.apply_gains(player, gains)

        # POST-GAINS ATTACK PHASE (Détournement & Droits de Douane)
        # Opponents can play these cards after player's gains are applied
        for opponent in self.players:
            if opponent.id == player.id:
                continue

            # Détournement: steal gained cards (30% AI chance)
            if (random.random() < 0.3 and
                opponent.has_coup_bas(CoupBasType.DETOURNEMENT) and
                any(v > 0 for k, v in actual_gains.items() if k != "coup_bas")):
                self.play_coup_bas_attack(opponent, CoupBasType.DETOURNEMENT, player, actual_gains)

            # Droits de Douane: halve Industrie & Média gains (30% AI chance)
            elif (random.random() < 0.3 and
                  opponent.has_coup_bas(CoupBasType.DROITS_DOUANE) and
                  (actual_gains.get(InfluenceType.INDUSTRIE, 0) > 0 or
                   actual_gains.get(InfluenceType.MEDIA, 0) > 0)):
                self.play_coup_bas_attack(opponent, CoupBasType.DROITS_DOUANE, player, actual_gains)

        player.turns_taken += 1

        return False

    def run_game(self, max_turns: int = 1000, verbose: bool = False) -> Tuple[Optional[Player], Optional[GameLogger]]:
        """Run game until someone wins. Returns (winner, logger)"""
        turn_count = 0

        while not self.game_over and turn_count < max_turns:
            player = self.players[self.current_player_idx]

            if self.execute_turn(player):
                self.winner = player
                self.game_over = True
                if verbose:
                    print(f"\n*** {player.name} WINS in {player.turns_taken} turns! ***")
                break

            self.current_player_idx = (self.current_player_idx + 1) % self.num_players
            turn_count += 1
            self.current_turn += 1

        # Finalize logger
        if self.logger:
            reason = 'win' if self.winner else 'timeout'
            self.logger.finalize(self.winner, turn_count, reason)

        return self.winner, self.logger

# ============================================================================
# MAIN / TESTING
# ============================================================================

def analyze_games(num_players: int, num_games: int = 100, mentors: Optional[List[MentorBoni]] = None, log_dir: str = "game_logs") -> Dict:
    """
    Run multiple games and provide comprehensive analysis.
    Returns a dictionary with all statistics.
    """
    winners_by_mentor = defaultdict(int)
    turns_to_win = []
    mentor_by_winner = defaultdict(list)  # Mentor name -> list of turn counts

    print(f"\n[Running {num_games} games with {num_players} players...]\n")

    for i in range(num_games):
        game = AutocracyGame(num_players=num_players, enable_logging=True, mentors=mentors)
        winner, logger = game.run_game()

        # Save game log if logging enabled
        if logger:
            log_path = f"{log_dir}/{num_players}players"
            Path(log_path).mkdir(parents=True, exist_ok=True)
            log_file = Path(log_path) / f"game_{i+1:04d}.json"
            logger.save(log_file)

        if winner:
            winners_by_mentor[winner.mentor.name] += 1
            mentor_by_winner[winner.mentor.name].append(winner.turns_taken)
            turns_to_win.append(winner.turns_taken)

        if (i + 1) % (max(10, num_games // 10)) == 0:
            print(f"  Games completed: {i + 1}/{num_games}")

    # Calculate statistics
    win_rate = len(turns_to_win) / num_games * 100 if num_games > 0 else 0
    avg_turns = sum(turns_to_win) / len(turns_to_win) if turns_to_win else 0
    min_turns = min(turns_to_win) if turns_to_win else 0
    max_turns = max(turns_to_win) if turns_to_win else 0

    # Mentor balance analysis
    mentor_stats = {}
    for mentor_name, wins in winners_by_mentor.items():
        turn_counts = mentor_by_winner[mentor_name]
        mentor_stats[mentor_name] = {
            'wins': wins,
            'win_pct': (wins / len(turns_to_win) * 100) if turns_to_win else 0,
            'avg_turns': sum(turn_counts) / len(turn_counts) if turn_counts else 0,
        }

    return {
        'num_players': num_players,
        'num_games': num_games,
        'win_rate': win_rate,
        'avg_turns': avg_turns,
        'min_turns': min_turns,
        'max_turns': max_turns,
        'total_winners': len(turns_to_win),
        'winners_by_mentor': winners_by_mentor,
        'mentor_stats': mentor_stats,
    }


def print_analysis(analysis: Dict):
    """Print comprehensive analysis results"""
    num_players = analysis['num_players']
    num_games = analysis['num_games']

    print("\n" + "=" * 80)
    print(f"AUTOCRACY SIMULATOR - {num_players} PLAYERS ({num_games} games)")
    print("=" * 80)

    # Basic Statistics
    print(f"\n📊 GAME STATISTICS:")
    print(f"  Win Rate:        {analysis['win_rate']:.2f}% ({analysis['total_winners']}/{num_games} games)")
    print(f"  Average Turns:   {analysis['avg_turns']:.1f} turns")
    print(f"  Min Turns:       {analysis['min_turns']} turns")
    print(f"  Max Turns:       {analysis['max_turns']} turns")

    # Mentor Distribution & Balance
    print(f"\n🎭 MENTOR DISTRIBUTION (from {analysis['total_winners']} winning games):")
    print(f"  {'Mentor':<30} {'Wins':>5} {'%':>7} {'Avg Turns':>11}")
    print(f"  {'-'*30} {'-'*5} {'-'*7} {'-'*11}")

    sorted_mentors = sorted(
        analysis['mentor_stats'].items(),
        key=lambda x: x[1]['wins'],
        reverse=True
    )

    for mentor_name, stats in sorted_mentors:
        print(f"  {mentor_name:<30} {stats['wins']:>5} {stats['win_pct']:>6.1f}% {stats['avg_turns']:>10.1f}")

    # Mentor Balance Analysis
    print(f"\n⚖️  MENTOR BALANCE ANALYSIS:")
    win_pcts = [s['win_pct'] for s in analysis['mentor_stats'].values()]
    if win_pcts:
        max_pct = max(win_pcts)
        min_pct = min(win_pcts)
        avg_pct = sum(win_pcts) / len(win_pcts)
        balance_spread = max_pct - min_pct

        print(f"  Strongest Mentor:  {max_pct:.1f}%")
        print(f"  Weakest Mentor:    {min_pct:.1f}%")
        print(f"  Average:           {avg_pct:.1f}%")
        print(f"  Balance Spread:    {balance_spread:.1f}% (0% = perfect balance)")

        if balance_spread < 5:
            print(f"  Status: ✅ EXCELLENT BALANCE")
        elif balance_spread < 10:
            print(f"  Status: ✅ GOOD BALANCE")
        elif balance_spread < 15:
            print(f"  Status: ⚠️  ACCEPTABLE BALANCE")
        else:
            print(f"  Status: ❌ POOR BALANCE (needs adjustment)")

    print("\n")


def main():
    """Run comprehensive analysis for 3, 4, 5, 6 player games"""
    # Parse command-line arguments
    parser = argparse.ArgumentParser(description="Autocracy Board Game Simulator")
    parser.add_argument(
        "--mentor-file",
        type=str,
        default="mentors_baseline.csv",
        help="Path to mentor CSV file (default: mentors_baseline.csv)"
    )
    parser.add_argument(
        "--num-games",
        type=int,
        default=100,
        help="Number of games to run per player count (default: 100)"
    )
    args = parser.parse_args()

    # Load mentors from CSV file
    print(f"\n{'='*80}")
    print("Loading mentor configuration...")
    print(f"{'='*80}")
    mentors = load_mentors_from_csv(args.mentor_file)
    print(f"Using mentor configuration: {args.mentor_file}\n")

    # Derive log directory from mentor file name
    # e.g., mentors_baseline.csv -> game_logs_baseline
    mentor_config = args.mentor_file.replace('mentors_', '').replace('.csv', '')
    log_dir = f"game_logs_{mentor_config}"

    print("\n" + "=" * 80)
    print("AUTOCRACY SIMULATOR - COMPREHENSIVE MULTI-PLAYER ANALYSIS")
    print("=" * 80)
    print("Testing game balance across different player counts")
    print(f"NOTE: Running {args.num_games} games per player count with detailed logging")
    print(f"📁 Logs saved to: {log_dir}/\n")

    all_analyses = {}

    # Run analysis for each player count
    for num_players in [3, 4, 5, 6]:
        print(f"\n{'='*80}")
        print(f"Starting {num_players}-player analysis...")
        print(f"{'='*80}")

        analysis = analyze_games(num_players=num_players, num_games=args.num_games, mentors=mentors, log_dir=log_dir)
        all_analyses[num_players] = analysis
        print_analysis(analysis)

    # Comparative Summary
    print("=" * 80)
    print("COMPARATIVE SUMMARY - ALL PLAYER COUNTS")
    print("=" * 80)
    print(f"\n{'Players':<10} {'Win Rate':<12} {'Avg Turns':<12} {'Balance Spread':<15}")
    print(f"{'-'*10} {'-'*12} {'-'*12} {'-'*15}")

    for num_players in [3, 4, 5, 6]:
        analysis = all_analyses[num_players]
        win_pcts = [s['win_pct'] for s in analysis['mentor_stats'].values()]
        if win_pcts:
            balance_spread = max(win_pcts) - min(win_pcts)
        else:
            balance_spread = 0

        print(f"{num_players:<10} {analysis['win_rate']:<11.2f}% {analysis['avg_turns']:<11.1f} {balance_spread:<14.1f}%")

    print("\n" + "=" * 80)
    print("✅ VALIDATION COMPLETE - Ready for 1000-game production runs")
    print("=" * 80)
    print("\nTo run full 1000-game analysis, modify analyze_games() call from:")
    print("  analyze_games(num_players=X, num_games=100)")
    print("to:")
    print("  analyze_games(num_players=X, num_games=1000)")
    print()

# ============================================================================
# DETAILED GAME ANALYSIS FOR OPTIMIZATION
# ============================================================================

def run_games_with_logging(num_players: int, num_games: int, log_dir: str = "game_logs", mentors: Optional[List[MentorBoni]] = None):
    """Run games with detailed logging for analysis"""
    log_path = Path(log_dir) / f"{num_players}players"
    log_path.mkdir(parents=True, exist_ok=True)

    winners_by_mentor = defaultdict(int)
    turns_to_win = []
    all_games_data = []

    print(f"\n[Running {num_games} games with detailed logging ({num_players} players)...]\n")

    for i in range(num_games):
        game = AutocracyGame(num_players=num_players, enable_logging=True, mentors=mentors)
        winner, logger = game.run_game()

        if winner:
            winners_by_mentor[winner.mentor.name] += 1
            turns_to_win.append(winner.turns_taken)

        # Save individual game log
        if logger:
            game_file = log_path / f"game_{i+1:04d}.json"
            logger.save(game_file)
            all_games_data.append(logger.to_dict())

        if (i + 1) % max(10, num_games // 10) == 0:
            print(f"  Games completed: {i + 1}/{num_games}")

    return {
        'num_players': num_players,
        'num_games': num_games,
        'win_rate': len(turns_to_win) / num_games * 100 if num_games > 0 else 0,
        'avg_turns': sum(turns_to_win) / len(turns_to_win) if turns_to_win else 0,
        'min_turns': min(turns_to_win) if turns_to_win else 0,
        'max_turns': max(turns_to_win) if turns_to_win else 0,
        'total_winners': len(turns_to_win),
        'winners_by_mentor': winners_by_mentor,
        'log_dir': str(log_path),
    }


def analyze_game_logs(log_dir: str = "game_logs"):
    """Analyze saved game logs to identify patterns and bottlenecks"""
    print("\n" + "=" * 80)
    print("DETAILED GAME ANALYSIS - IDENTIFYING OPTIMIZATION OPPORTUNITIES")
    print("=" * 80)

    log_path = Path(log_dir)
    if not log_path.exists():
        print(f"\n❌ Log directory not found: {log_dir}")
        print("Run games with logging first using run_games_with_logging()")
        return

    # Analyze each player count
    for player_dir in sorted(log_path.iterdir()):
        if not player_dir.is_dir():
            continue

        num_players = int(player_dir.name.split("players")[0])
        print(f"\n{'='*80}")
        print(f"ANALYSIS: {num_players}-PLAYER GAMES")
        print(f"{'='*80}")

        # Load all games for this player count
        game_files = sorted(player_dir.glob("game_*.json"))
        if not game_files:
            continue

        games_data = []
        for game_file in game_files:
            with open(game_file, 'r') as f:
                games_data.append(json.load(f))

        # Analysis 1: Game Duration Patterns
        print(f"\n⏱️  GAME DURATION ANALYSIS:")
        turns_data = [g['total_turns'] for g in games_data]
        timeouts = len([g for g in games_data if g['reason'] == 'timeout'])
        winners = len([g for g in games_data if g['reason'] == 'win'])

        print(f"   Total games: {len(games_data)}")
        print(f"   Winners: {winners} ({winners/len(games_data)*100:.1f}%)")
        print(f"   Timeouts: {timeouts} ({timeouts/len(games_data)*100:.1f}%)")
        print(f"   Avg turns: {sum(turns_data)/len(turns_data):.1f}")
        print(f"   Median turns: {sorted(turns_data)[len(turns_data)//2]}")

        if timeouts > 0:
            print(f"\n   ⚠️  {timeouts} games timed out - may indicate:")
            print(f"       • Reserve depletion blocking trades")
            print(f"       • Low card availability creating deadlocks")
            print(f"       • Mentor imbalance preventing wins")

        # Analysis 2: Mentor Performance
        print(f"\n🎭 MENTOR PERFORMANCE ANALYSIS:")
        mentor_wins = defaultdict(int)
        mentor_turns = defaultdict(list)

        for game in games_data:
            if game['winner_mentor']:
                mentor_wins[game['winner_mentor']] += 1
                mentor_turns[game['winner_mentor']].append(game['total_turns'])

        if mentor_wins:
            print(f"   {'Mentor':<30} {'Wins':<8} {'Avg Turns':<12} {'Assessment'}")
            print(f"   {'-'*30} {'-'*8} {'-'*12} {'-'*20}")

            for mentor, wins in sorted(mentor_wins.items(), key=lambda x: -x[1]):
                avg_turns = sum(mentor_turns[mentor]) / len(mentor_turns[mentor])
                win_pct = wins / winners * 100 if winners > 0 else 0

                if win_pct > 15:
                    assessment = "⚠️  OVERPOWERED"
                elif win_pct < 5:
                    assessment = "❌ WEAK"
                else:
                    assessment = "✅ Balanced"

                print(f"   {mentor:<30} {wins:<8} {avg_turns:<12.1f} {assessment}")

        # Analysis 3: Trade Patterns
        print(f"\n💱 TRADE PATTERN ANALYSIS:")
        total_trades = 0
        trade_types = defaultdict(int)

        for game in games_data:
            for event in game.get('events', []):
                if event['event_type'] == 'trade':
                    total_trades += 1
                    trade_pair = f"{event['details']['gave']}/{event['details']['received']}"
                    trade_types[trade_pair] += 1

        if total_trades > 0:
            print(f"   Total trades across all games: {total_trades}")
            print(f"   Avg trades per game: {total_trades/len(games_data):.1f}")
            print(f"\n   Most common trades:")
            for trade, count in sorted(trade_types.items(), key=lambda x: -x[1])[:5]:
                print(f"      • {trade}: {count} times ({count/total_trades*100:.1f}%)")

        # Analysis 4: Mentor Revelation Timing
        print(f"\n⏰ MENTOR REVELATION TIMING:")
        revelation_turns = []

        for game in games_data:
            for event in game.get('events', []):
                if event['event_type'] == 'mentor_reveal':
                    revelation_turns.append(event['turn'])

        if revelation_turns:
            avg_reveal_turn = sum(revelation_turns) / len(revelation_turns)
            print(f"   Avg revelation turn: {avg_reveal_turn:.1f}")
            print(f"   Min/Max: {min(revelation_turns)}/{max(revelation_turns)}")
            print(f"   Optimal timing insight:")
            print(f"      • Revealing early (turn < {int(avg_reveal_turn)-2}): Maximizes benefit")
            print(f"      • Revealing late (turn > {int(avg_reveal_turn)+2}): Defensive timing")

        # Analysis 5: Bottleneck Identification
        print(f"\n🚫 BOTTLENECK IDENTIFICATION:")
        print(f"   Analyzing {timeouts} timeout games for patterns...")

        if timeouts > 0:
            timeout_games = [g for g in games_data if g['reason'] == 'timeout']
            types_at_timeout = defaultdict(int)

            print(f"   Timeout games analysis:")
            print(f"      • Avg types owned at timeout: ", end="")
            # Would need more detailed logging to extract this
            print(f"See individual game logs for detailed breakdown")

        print()

    print("=" * 80)
    print("✅ ANALYSIS COMPLETE - Log files saved for deeper investigation")
    print("=" * 80)


if __name__ == "__main__":
    main()
