/**
 * Game Constants
 */

import { InfluenceType, CoupBasType } from "../types/game.js";

// Influence deck composition
export const INFLUENCE_DECK: Record<InfluenceType, number> = {
  [InfluenceType.INDUSTRIE]: 60,
  [InfluenceType.MEDIA]: 24,
  [InfluenceType.JUSTICE]: 18,
  [InfluenceType.ARMEE]: 12,
  [InfluenceType.POLITIQUE]: 6,
};

// Card values for AI decision-making
export const CARD_VALUES: Record<InfluenceType, number> = {
  [InfluenceType.INDUSTRIE]: 1,
  [InfluenceType.MEDIA]: 5,
  [InfluenceType.JUSTICE]: 10,
  [InfluenceType.ARMEE]: 20,
  [InfluenceType.POLITIQUE]: 40,
};

// Exchange rates: how many cards needed to trade for 1
export const EXCHANGE_RATES: Record<string, number> = {
  "Industrie->Média": 5,
  "Média->Industrie": 1 / 5,
  "Média->Justice": 2,
  "Justice->Média": 1 / 2,
  "Justice->Armée": 2,
  "Armée->Justice": 1 / 2,
  "Armée->Politique": 2,
  "Politique->Armée": 1 / 2,
};

// Dice faces
export const DIE_1_FACES = [
  InfluenceType.INDUSTRIE,
  InfluenceType.INDUSTRIE,
  InfluenceType.INDUSTRIE,
  InfluenceType.INDUSTRIE,
  InfluenceType.INDUSTRIE,
  InfluenceType.MEDIA,
  InfluenceType.MEDIA,
  InfluenceType.JUSTICE,
  InfluenceType.JUSTICE,
  "coup_bas",
  "coup_bas",
  InfluenceType.POLITIQUE,
];

export const DIE_2_FACES = [
  InfluenceType.INDUSTRIE,
  InfluenceType.INDUSTRIE,
  InfluenceType.INDUSTRIE,
  InfluenceType.INDUSTRIE,
  InfluenceType.INDUSTRIE,
  InfluenceType.MEDIA,
  InfluenceType.MEDIA,
  InfluenceType.MEDIA,
  InfluenceType.JUSTICE,
  InfluenceType.JUSTICE,
  "coup_bas",
  InfluenceType.ARMEE,
];

// Coup Bas deck composition
export const COUP_BAS_QUANTITIES: Record<CoupBasType, number> = {
  [CoupBasType.NATIONALISATION]: 4,
  [CoupBasType.REVOLTE]: 4,
  [CoupBasType.ESPIONNAGE]: 4,
  [CoupBasType.FAKE_NEWS]: 4,
  [CoupBasType.CHANTAGE]: 3,
  [CoupBasType.OPINION_PUBLIQUE]: 3,
  [CoupBasType.DETOURNEMENT]: 3,
  [CoupBasType.DROITS_DOUANE]: 3,
  [CoupBasType.BLOCUS]: 3,
  [CoupBasType.CORRUPTION]: 2,
  [CoupBasType.REPRESSION]: 2,
  [CoupBasType.DESTITUTION]: 1,
};

// Total coup bas cards
export const TOTAL_COUP_BAS_CARDS = Object.values(COUP_BAS_QUANTITIES).reduce(
  (a, b) => a + b,
  0
);

// Game rules
export const MAX_COUP_BAS_HAND = 6;
export const MAX_TURNS = 1000;
export const WIN_CONDITION_TYPES = 5; // Need 1 of each of 5 influence types
