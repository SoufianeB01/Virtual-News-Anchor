export interface Visual {
    type: 'afbeelding';
    titel: string;
    url: string;
    bron: string;
    bron_url: string;
    maker: string;
    licentie: string;
    licentie_url: string;
    beschrijving: string;
}

export interface VisualResponse {
    spraak_id: number;
    visual: Visual | null;
}
