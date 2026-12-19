import { useEffect, useState } from 'react';
import { ChevronLeft, ChevronRight, Pause, Play, ZoomIn, ZoomOut } from 'lucide-react';
import type { PlayerCtx } from '../../pages/player/PlayerApp';
import type { CameraRecord, CameraScene } from '../../types';
import { cameraList } from '../../content/shared/map';

/** Quadro de CFTV desenhado em SVG (placeholder original até haver imagens). */
export function CamFrame({ scene, cam, time, zoom }: { scene: CameraScene; cam: string; time: string; zoom?: boolean }) {
  const person = (x: number, h = 1, k = 0) => (
    <g key={k} transform={`translate(${x} ${150 - 60 * h}) scale(${h})`} fill="#0b0f0c" opacity="0.85">
      <circle cx="0" cy="0" r="9" />
      <path d="M-12 14 Q0 8 12 14 L14 58 L-14 58Z" />
    </g>
  );
  return (
    <div className={`cam-frame ${zoom ? 'zoomed' : ''} scene-${scene}`}>
      <svg viewBox="0 0 320 200" preserveAspectRatio="xMidYMid slice" aria-hidden="true">
        <rect width="320" height="200" fill="#5d6b62" />
        <path d="M0 150 L320 150 L320 200 L0 200Z" fill="#46524a" />
        <path d="M0 0 L60 40 L60 150 L0 200Z" fill="#525f56" />
        <path d="M320 0 L260 40 L260 150 L320 200Z" fill="#525f56" />
        <rect x="60" y="40" width="200" height="110" fill="#6b7a70" />
        {scene === 'porta-aberta' || scene === 'grupo-porta' ? (
          <g>
            <rect x="130" y="140" width="60" height="14" fill="#1c201d" />
            <rect x="130" y="128" width="60" height="12" fill="#2c332e" transform={scene === 'porta-aberta' ? 'rotate(-35 130 140)' : ''} />
          </g>
        ) : (
          <rect x="140" y="70" width="40" height="80" fill="#3d4741" />
        )}
        {scene === 'pessoas' && [person(100, 1, 1), person(210, 0.9, 2)]}
        {scene === 'silhueta' && person(170, 1.1, 1)}
        {scene === 'grupo-porta' && [80, 110, 135, 185, 215, 245].map((x, i) => person(x, 0.85 + (i % 2) * 0.08, i))}
      </svg>
      {(scene === 'interferencia' || scene === 'sem-sinal') && <div className="cam-noise" />}
      {scene === 'sem-sinal' && <div className="cam-nosignal">SEM SINAL</div>}
      <div className="cam-osd">
        <span>{cam}</span>
        <span className="rec">● REC</span>
        <span>{time}</span>
      </div>
    </div>
  );
}

export function CamerasPage(ctx: PlayerCtx) {
  const { hidden, clock, state } = ctx;
  const [cam, setCam] = useState(cameraList[0].id);
  const [zoom, setZoom] = useState(false);
  const [record, setRecord] = useState<CameraRecord | null>(null);
  const [frame, setFrame] = useState(0);
  const [playing, setPlaying] = useState(false);

  useEffect(() => {
    if (!playing || !record) return;
    const t = setInterval(() => setFrame((f) => (f + 1 < record.frames.length ? f + 1 : (setPlaying(false), f))), state.settings.reduceEffects ? 4000 : 2500);
    return () => clearInterval(t);
  }, [playing, record, state.settings.reduceEffects]);

  const level = state.theme ?? ctx.cv.level;
  const liveScene: CameraScene = level >= 5 ? 'sem-sinal' : level >= 3 && cam === 'CAM 06' ? 'interferencia' : cam === 'CAM 01' ? 'pessoas' : 'vazio';
  const fr = record?.frames[frame];

  return (
    <div className="page cctv">
      <h1 className="page-title">Câmeras</h1>
      <div className="cctv-screen">
        {record && fr ? (
          <CamFrame scene={fr.scene} cam={`${record.cam} · ${record.date}`} time={fr.at} zoom={zoom} />
        ) : (
          <CamFrame scene={liveScene} cam={`${cam} · AO VIVO`} time={clock} zoom={zoom} />
        )}
        {record && fr && <p className="cam-caption">{fr.caption}</p>}
      </div>
      <div className="cctv-controls">
        <button className="kbtn" onClick={() => setFrame((f) => Math.max(0, f - 1))} disabled={!record || frame === 0} aria-label="Voltar no tempo"><ChevronLeft /></button>
        <button className="kbtn kbtn-main" onClick={() => setPlaying((p) => !p)} disabled={!record} aria-label={playing ? 'Pausar' : 'Reproduzir'}>{playing ? <Pause /> : <Play />}</button>
        <button className="kbtn" onClick={() => setFrame((f) => Math.min((record?.frames.length ?? 1) - 1, f + 1))} disabled={!record || frame >= (record?.frames.length ?? 1) - 1} aria-label="Avançar no tempo"><ChevronRight /></button>
        <button className="kbtn" onClick={() => setZoom((z) => !z)} aria-label={zoom ? 'Reduzir' : 'Ampliar'}>{zoom ? <ZoomOut /> : <ZoomIn />}</button>
        {record && <button className="btn btn-ghost" onClick={() => { setRecord(null); setPlaying(false); }}>Ao vivo</button>}
      </div>
      {record && (
        <div className="cctv-timeline" role="group" aria-label="Linha do tempo do registro">
          {record.frames.map((f, i) => (
            <button key={i} className={`chip ${i === frame ? 'active' : ''}`} onClick={() => setFrame(i)}>{f.at}</button>
          ))}
        </div>
      )}
      <div className="cam-grid" role="tablist" aria-label="Câmeras">
        {cameraList.map((c) => (
          <button key={c.id} role="tab" aria-selected={cam === c.id && !record} className={`cam-btn ${cam === c.id && !record ? 'active' : ''}`} onClick={() => { setCam(c.id); setRecord(null); }}>
            <strong>{c.id}</strong>
            <span>{c.label}</span>
          </button>
        ))}
      </div>
      <section className="cctv-files">
        <h2 className="section-title">Registros gravados</h2>
        <ul>
          {hidden.cameraRecords.map((r) => (
            <li key={r.id}>
              <button className={`file-row ${record?.id === r.id ? 'active' : ''}`} onClick={() => { setRecord(r); setFrame(0); setPlaying(false); }}>
                <span>{r.date} — {r.duration}</span>
                <span className="muted">{r.cam} · {r.label}</span>
              </button>
            </li>
          ))}
        </ul>
        <p className="cctv-footer">{hidden.cameraFooter}</p>
      </section>
    </div>
  );
}
