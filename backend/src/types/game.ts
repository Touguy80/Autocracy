/**
 * Game Types - TypeScript definitions for Autocracy
 */

export enum InfluenceType {
  INDUSTRIE = "Industrie",
  MEDIA = "Média",
  JUSTICE = "Justice",
  ARMEE = "Armée",
  POLITIQUE = "Politique",
}

export enum CoupBasType {
  NATIONALISATION = "Nationalisation",
  REVOLTE = "Révolte",
  ESPIONNAGE = "Espionnage",
  CHANTAGE = "Chantage",
  CORRUPTION = "Corruption",
  OPINION_PUBLIQUE = "Opinion Publique",
  FAKE_NEWS = "Fake News",
  DETOURNEMENT = "Détournement",
  REPRESSION = "Répression",
  DROITS_DOUANE = "Droits de Douane",
  BLOCUS = "Blocus",
  DESTITUTION = "Destitution",
}

export enum HiddenBonusUsage {
  PIOCHER = "Piocher",
  PERMANENT = "Permanent",
  UTILISER_REVELATION = "Utiliser à la révélation",
}

export interface MentorBoni {
  name: string;
  primary_type: string;
  revealed_1: Record<InfluenceType, number>;
  revealed_2: Record<string, number>;
  hidden_1: Record<InfluenceType, number>;
  hidden_2_card: string;
  hidden_2_usage: HiddenBonusUsage;
  value: number;
}

export interface PlayerState {
  id: number;
  name: string;
  playerId: string;
  mentor: MentorBoni | null;
  mentor_revealed: boolean;
  influence: Record<InfluenceType, number>;
  coup_bas_hand: CoupBasType[];
  turns_taken: number;
  has_won: boolean;
  skipped_next_turn: boolean;
  has_repression: boolean;
  blocus_active: boolean;
  opinion_publique_active: boolean;
}

export interface GameState {
  id: string;
  status: "waiting" | "in_progress" | "finished";
  num_players: number;
  players: PlayerState[];
  current_turn: number;
  current_player_idx: number;
  game_over: boolean;
  winner: PlayerState | null;
  influence_reserve: Record<InfluenceType, number>;
  coup_bas_deck: CoupBasType[];
  coup_bas_discard: CoupBasType[];
  created_at: Date;
  started_at: Date | null;
  finished_at: Date | null;
}

export interface TradeRequest {
  player_id: string;
  give_type: InfluenceType;
  give_count: number;
  get_type: InfluenceType;
}

export interface CoupBasRequest {
  player_id: string;
  coup_bas_type: CoupBasType;
  target_id: string;
}

export interface GameEvent {
  turn: number;
  player_id: number;
  player_name: string;
  event_type: string;
  details: Record<string, any>;
  timestamp: Date;
}
