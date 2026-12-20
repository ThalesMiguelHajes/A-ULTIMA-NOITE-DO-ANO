// Gera supabase/.pins.sql (fora do git) com os PINs de content-src/profiles.ts.
// Cole o arquivo gerado no SQL Editor do Supabase depois da migration.
import { writeFileSync } from 'node:fs';
import { profiles } from '../content-src/profiles';

// j2 (Leroy, agora NPC) e j6 ficam fora da mesa ao vivo.
const rows = profiles.filter((p) => !['j2', 'j6'].includes(p.id)).map((p) => `  ('${p.id}', extensions.crypt('${p.pin}', extensions.gen_salt('bf')))`).join(',\n');
writeFileSync('supabase/.pins.sql', `insert into private.pins (player_id, pin_hash) values\n${rows}\non conflict (player_id) do update set pin_hash = excluded.pin_hash;\ndelete from private.pins where player_id in ('j2', 'j6');\n`);
console.log('supabase/.pins.sql gerado (não versionado).');
