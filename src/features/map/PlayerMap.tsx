// Mapa do jogador com o próprio marcador (posicionado pelo mestre, ao vivo).
import { useEffect, useState } from 'react';
import type { MapLocation, ProfileId } from '../../types';
import { MapView, placeAt } from './MapView';
import { subscribeTokens, type TokenRow } from '../../services/maptokens';

export function PlayerMap({ me, name, locations, extraPaths, level, live }: { me: ProfileId; name: string; locations: MapLocation[]; extraPaths: { d: string }[]; level: number; live: boolean }) {
  const [row, setRow] = useState<TokenRow | null>(null);
  useEffect(() => (live ? subscribeTokens(me, (rows) => setRow(rows.find((r) => r.id === me && r.visible) ?? null)) : undefined), [me, live]);
  const place = row ? placeAt(locations, row.x, row.y) : null;
  const short = name.split(' ').filter(Boolean).slice(0, 2).map((w) => w[0]).join('').toUpperCase();
  return (
    <>
      {row && <p className="map-here">📍 Você está em: <strong>{place?.name ?? 'área externa'}</strong></p>}
      <MapView locations={locations} extraPaths={extraPaths} level={level}
        tokens={row ? [{ id: me, label: name, short, color: '#b5121b', x: row.x, y: row.y }] : []} />
    </>
  );
}
