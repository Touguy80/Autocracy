/**
 * Autocracy Game Engine
 * Main game logic implementation
 */

import { v4 as uuidv4 } from "uuid";
import {
  GameState,
  PlayerState,
  InfluenceType,
  CoupBasType,
  MentorBoni,
  HiddenBonusUsage,
  GameEvent,
} from "../types/game.js";
import {
  INFLUENCE_DECK,
  CARD_VALUES,
  EXCHANGE_RATES,
  DIE_1_FACES,
  DIE_2_FACES,
  COUP_BAS_QUANTITIES,
  MAX_COUP_BAS_HAND,
} from "../data/constants.js";
import { MENTORS } from "../data/mentors.js";

export class AutocracyGame {
  private gameState: GameState;
  private events: GameEvent[] = [];

  constructor(num_players: number) {
    this.gameState = {
      id: uuidv4(),
      status: "waiting",
      num_players,
      players: [],
      current_turn: 0,
      current_player_idx: 0,
      game_over: false,
      winner: null,
      influence_reserve: { ...INFLUENCE_DECK },
      coup_bas_deck: [],
      coup_bas_discard: [],
      created_at: new Date(),
      started_at: null,
      finished_at: null,
    };

    this.initializeCoupBasDeck();
  }

  /**
   * Initialize the coup bas deck with correct quantities
   */
  private initializeCoupBasDeck(): void {
    const deck: CoupBasType[] = [];

    for (const [coupType, quantity] of Object.entries(COUP_BAS_QUANTITIES)) {
      for (let i = 0; i < quantity; i++) {
        deck.push(coupType as CoupBasType);
      }
    }

    // Shuffle deck
    for (let i = deck.length - 1; i > 0; i--) {
      const j = Math.floor(Math.random() * (i + 1));
      [deck[i], deck[j]] = [deck[j], deck[i]];
    }

    this.gameState.coup_bas_deck = deck;
  }

  /**
   * Add a player to the game
   */
  addPlayer(name: string, playerId: string): boolean {
    if (this.gameState.players.length >= this.gameState.num_players) {
      return false;
    }

    const player: PlayerState = {
      id: this.gameState.players.length,
      name,
      playerId,
      mentor: null,
      mentor_revealed: false,
      influence: {
        [InfluenceType.INDUSTRIE]: 0,
        [InfluenceType.MEDIA]: 0,
        [InfluenceType.JUSTICE]: 0,
        [InfluenceType.ARMEE]: 0,
        [InfluenceType.POLITIQUE]: 0,
      },
      coup_bas_hand: [],
      turns_taken: 0,
      has_won: false,
      skipped_next_turn: false,
      has_repression: false,
      blocus_active: false,
      opinion_publique_active: false,
    };

    this.gameState.players.push(player);
    return true;
  }

  /**
   * Start the game - assign mentors and initial cards
   */
  startGame(): boolean {
    if (this.gameState.players.length !== this.gameState.num_players) {
      return false;
    }

    // Shuffle mentors and assign to players
    let mentors = [...MENTORS];
    for (let i = mentors.length - 1; i > 0; i--) {
      const j = Math.floor(Math.random() * (i + 1));
      [mentors[i], mentors[j]] = [mentors[j], mentors[i]];
    }

    for (let i = 0; i < this.gameState.players.length; i++) {
      const player = this.gameState.players[i];
      const mentor = mentors[i];

      player.mentor = mentor;

      // Apply revealed_1 bonuses
      for (const [influenceType, count] of Object.entries(mentor.revealed_1)) {
        const type = influenceType as InfluenceType;
        this.addInfluence(player, type, count);
      }

      // Apply revealed_2 coup bas bonuses
      if (mentor.revealed_2["coup_bas"]) {
        for (let j = 0; j < mentor.revealed_2["coup_bas"]; j++) {
          const card = this.drawCoupBas();
          if (card) {
            player.coup_bas_hand.push(card);
          }
        }
      }
    }

    this.gameState.status = "in_progress";
    this.gameState.started_at = new Date();
    return true;
  }

  /**
   * Get current game state
   */
  getState(): GameState {
    return { ...this.gameState };
  }

  /**
   * Get current player
   */
  getCurrentPlayer(): PlayerState | null {
    return this.gameState.players[this.gameState.current_player_idx] || null;
  }

  /**
   * Get a player by ID
   */
  getPlayer(playerId: string): PlayerState | null {
    return this.gameState.players.find((p) => p.playerId === playerId) || null;
  }

  /**
   * Add influence to a player
   */
  private addInfluence(
    player: PlayerState,
    type: InfluenceType,
    count: number
  ): void {
    player.influence[type] = Math.max(0, player.influence[type] + count);
  }

  /**
   * Remove influence from a player
   */
  private removeInfluence(
    player: PlayerState,
    type: InfluenceType,
    count: number
  ): number {
    const actual = Math.min(count, player.influence[type]);
    player.influence[type] -= actual;
    return actual;
  }

  /**
   * Draw a coup bas card from the deck
   */
  private drawCoupBas(): CoupBasType | null {
    if (this.gameState.coup_bas_deck.length === 0) {
      if (this.gameState.coup_bas_discard.length === 0) {
        return null;
      }
      // Reshuffle discard into deck
      this.gameState.coup_bas_deck = this.gameState.coup_bas_discard;
      this.gameState.coup_bas_discard = [];

      // Shuffle
      for (let i = this.gameState.coup_bas_deck.length - 1; i > 0; i--) {
        const j = Math.floor(Math.random() * (i + 1));
        [this.gameState.coup_bas_deck[i], this.gameState.coup_bas_deck[j]] = [
          this.gameState.coup_bas_deck[j],
          this.gameState.coup_bas_deck[i],
        ];
      }
    }

    if (this.gameState.coup_bas_deck.length === 0) {
      return null;
    }

    return this.gameState.coup_bas_deck.pop() || null;
  }

  /**
   * Discard a coup bas card
   */
  private discardCoupBas(coup: CoupBasType): void {
    this.gameState.coup_bas_discard.push(coup);
  }

  /**
   * Check if a trade is valid
   */
  validateTrade(
    player: PlayerState,
    give_type: InfluenceType,
    give_count: number,
    get_type: InfluenceType
  ): boolean {
    // Check player has cards
    if (player.influence[give_type] < give_count) {
      return false;
    }

    // Check blocus
    if (player.blocus_active) {
      return false;
    }

    // Check exchange rate exists
    const key = `${give_type}->${get_type}`;
    const rate = this.getExchangeRate(give_type, get_type);
    if (rate === null) {
      return false;
    }

    // Calculate how many we'd receive
    const receive_count = Math.floor(give_count / rate);

    // Must receive at least 1 card
    if (receive_count === 0) {
      return false;
    }

    // Check reserve has cards
    if (this.gameState.influence_reserve[get_type] < receive_count) {
      return false;
    }

    return true;
  }

  /**
   * Get exchange rate between two influence types
   */
  private getExchangeRate(from: InfluenceType, to: InfluenceType): number | null {
    const key = `${from}->${to}`;
    if (key in EXCHANGE_RATES) {
      return EXCHANGE_RATES[key];
    }
    return null;
  }

  /**
   * Execute a trade
   */
  executeTrade(
    player: PlayerState,
    give_type: InfluenceType,
    give_count: number,
    get_type: InfluenceType
  ): boolean {
    if (!this.validateTrade(player, give_type, give_count, get_type)) {
      return false;
    }

    const rate = this.getExchangeRate(give_type, get_type)!;
    const receive_count = Math.floor(give_count / rate);

    // Execute transaction
    this.removeInfluence(player, give_type, give_count);
    this.addInfluence(player, get_type, receive_count);

    this.gameState.influence_reserve[give_type] += give_count;
    this.gameState.influence_reserve[get_type] -= receive_count;

    // Log event
    this.logEvent({
      turn: this.gameState.current_turn,
      player_id: player.id,
      player_name: player.name,
      event_type: "trade",
      details: {
        gave: give_type,
        gave_count,
        received: get_type,
        received_count,
      },
      timestamp: new Date(),
    });

    return true;
  }

  /**
   * Check win condition for a player
   */
  checkWinCondition(player: PlayerState): boolean {
    const required = new Set([
      InfluenceType.INDUSTRIE,
      InfluenceType.MEDIA,
      InfluenceType.JUSTICE,
      InfluenceType.ARMEE,
      InfluenceType.POLITIQUE,
    ]);

    const has = new Set(
      Object.entries(player.influence)
        .filter(([_, count]) => count > 0)
        .map(([type, _]) => type as InfluenceType)
    );

    return Array.from(required).every((type) => has.has(type));
  }

  /**
   * Log a game event
   */
  private logEvent(event: GameEvent): void {
    this.events.push(event);
  }

  /**
   * Get all logged events
   */
  getEvents(): GameEvent[] {
    return [...this.events];
  }

  /**
   * Roll single die
   */
  private rollSingleDie(die_num: 1 | 2): any {
    const die = die_num === 1 ? DIE_1_FACES : DIE_2_FACES;
    return die[Math.floor(Math.random() * die.length)];
  }

  /**
   * Roll both dice
   */
  private rollDice(): [any, any] {
    const die1 = DIE_1_FACES[Math.floor(Math.random() * DIE_1_FACES.length)];
    const die2 = DIE_2_FACES[Math.floor(Math.random() * DIE_2_FACES.length)];
    return [die1, die2];
  }

  /**
   * Calculate gains from dice roll
   */
  private calculateGains(
    player: PlayerState,
    die1_result: any,
    die2_result: any
  ): Record<string, number> {
    const gains: Record<string, number> = {};

    for (const die_result of [die1_result, die2_result]) {
      if (die_result === "coup_bas") {
        gains["coup_bas"] = (gains["coup_bas"] || 0) + 1;
      } else if (Object.values(InfluenceType).includes(die_result)) {
        const type = die_result as InfluenceType;
        const player_cards = player.influence[type];
        const total = player_cards + 1;
        const gain = Math.floor(total / 2);
        gains[type] = (gains[type] || 0) + gain;
      }
    }

    return gains;
  }

  /**
   * Apply gains to a player
   */
  private applyGains(player: PlayerState, gains: Record<string, number>): void {
    // Apply Opinion Publique doubling if active
    if (player.opinion_publique_active) {
      for (const key in gains) {
        if (key !== "coup_bas") {
          gains[key] *= 2;
        }
      }
      player.opinion_publique_active = false;
    }

    // Apply influence gains
    for (const [type, count] of Object.entries(gains)) {
      if (type === "coup_bas") {
        for (let i = 0; i < count; i++) {
          if (player.coup_bas_hand.length < MAX_COUP_BAS_HAND) {
            const card = this.drawCoupBas();
            if (card) {
              player.coup_bas_hand.push(card);
            }
          }
        }
      } else {
        const influenceType = type as InfluenceType;
        const available = Math.min(
          count,
          this.gameState.influence_reserve[influenceType]
        );
        this.addInfluence(player, influenceType, available);
        this.gameState.influence_reserve[influenceType] -= available;
      }
    }
  }

  /**
   * Execute a complete turn
   */
  async executeTurn(player: PlayerState): Promise<boolean> {
    // Check if skipped
    if (player.skipped_next_turn) {
      player.skipped_next_turn = false;
      player.blocus_active = false;
      return false;
    }

    // Check win condition before dice roll
    if (this.checkWinCondition(player)) {
      player.has_won = true;
      this.gameState.winner = player;
      this.gameState.game_over = true;
      this.gameState.finished_at = new Date();
      this.logEvent({
        turn: this.gameState.current_turn,
        player_id: player.id,
        player_name: player.name,
        event_type: "win",
        details: { reason: "win_condition" },
        timestamp: new Date(),
      });
      return true;
    }

    // Dice roll phase
    const [die1, die2] = this.rollDice();
    const gains = this.calculateGains(player, die1, die2);
    this.applyGains(player, gains);

    // Clear blocus after roll
    player.blocus_active = false;
    player.turns_taken += 1;

    return false;
  }

  /**
   * Advance to next player
   */
  nextTurn(): void {
    this.gameState.current_player_idx =
      (this.gameState.current_player_idx + 1) % this.gameState.num_players;
    this.gameState.current_turn += 1;
  }

  /**
   * Check if game is over
   */
  isGameOver(): boolean {
    return this.gameState.game_over;
  }

  /**
   * Get game status for API response
   */
  getStatus() {
    return {
      id: this.gameState.id,
      status: this.gameState.status,
      num_players: this.gameState.num_players,
      current_turn: this.gameState.current_turn,
      current_player: this.gameState.current_player_idx,
      players: this.gameState.players.map((p) => ({
        id: p.playerId,
        name: p.name,
        mentor: p.mentor?.name,
        mentor_revealed: p.mentor_revealed,
        influence: p.influence,
        coup_bas_count: p.coup_bas_hand.length,
        turns_taken: p.turns_taken,
      })),
      winner: this.gameState.winner
        ? {
            id: this.gameState.winner.playerId,
            name: this.gameState.winner.name,
          }
        : null,
    };
  }
}
