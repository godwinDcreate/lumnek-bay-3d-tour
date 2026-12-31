import { useCallback, useEffect, useMemo, useRef, useState } from 'react';

import { FLOORS, FRAMES, RENDERS, roomTabs, units } from './data';
import Pano from './Pano';
import { floorShapes } from './project';
import './style.css';

type Mode = 'building' | 'floor' | 'inside' | 'arrival' | 'beach';
type Plan = Record<string, [number, number][]>;

const peso = (n: number) => `₱${n.toLocaleString('en-PH')}`;
const frameSrc = (n: number) => `${RENDERS}/ring/${String(n).padStart(2, '0')}.jpg`;

// Turns the tower by stepping through the rendered angles.
function Turntable({ hover, onHover, onFloor }: { hover: number; onHover: (n: number) => void; onFloor: (n: number) => void }) {
  const canvas = useRef<HTMLCanvasElement>(null);
  const images = useRef<HTMLImageElement[]>([]);
  const pos = useRef(0);
  const goal = useRef(0);
  const [frame, setFrame] = useState(0);
  const [loaded, setLoaded] = useState(0);
  const [touched, setTouched] = useState(false);
  const dragged = useRef(0);

  const draw = useCallback((n: number) => {
    const c = canvas.current;
    const img = images.current[n];
    if (c && img?.complete && img.naturalWidth) c.getContext('2d')!.drawImage(img, 0, 0, c.width, c.height);
  }, []);

  useEffect(() => {
    let live = true;
    images.current = Array.from({ length: FRAMES }, (_, n) => {
      const img = new Image();
      img.onload = () => {
        if (!live) return;
        setLoaded((l) => l + 1);
        if (n === ((Math.round(pos.current) % FRAMES) + FRAMES) % FRAMES) draw(n);
      };
      img.src = frameSrc(n);
      return img;
    });
    return () => { live = false; };
  }, [draw]);

  useEffect(() => {
    let id = 0;
    const tick = () => {
      pos.current += (goal.current - pos.current) * 0.16;
      const n = ((Math.round(pos.current) % FRAMES) + FRAMES) % FRAMES;
      setFrame((old) => (old === n ? old : n));
      id = requestAnimationFrame(tick);
    };
    id = requestAnimationFrame(tick);
    const key = (e: KeyboardEvent) => {
      if ((e.target as HTMLElement).tagName === 'INPUT') return;
      if (e.key === 'ArrowLeft') goal.current = Math.round(goal.current) - 1;
      if (e.key === 'ArrowRight') goal.current = Math.round(goal.current) + 1;
    };
    window.addEventListener('keydown', key);
    return () => { cancelAnimationFrame(id); window.removeEventListener('keydown', key); };
  }, []);

  useEffect(() => draw(frame), [frame, draw]);
  const shapes = useMemo(() => floorShapes(frame), [frame]);

  const last = useRef<number | null>(null);
  return (
    <div
      className="turn"
      onPointerDown={(e) => { last.current = e.clientX; dragged.current = 0; }}
      onPointerMove={(e) => {
        if (last.current === null || !e.buttons) return;
        const dx = e.clientX - last.current;
        last.current = e.clientX;
        dragged.current += Math.abs(dx);
        goal.current -= (dx / Math.max(500, window.innerWidth)) * FRAMES;
        if (dragged.current > 6) setTouched(true);
      }}
      onPointerUp={() => { last.current = null; goal.current = Math.round(goal.current); }}
      onPointerLeave={() => { last.current = null; }}
    >
      <img className="blur" src={`${RENDERS}/stills/arrival.jpg`} alt="" draggable={false} />
      <div className="stage">
        <canvas ref={canvas} width={1920} height={1200} role="img" aria-label="Concept tower at sunset. Use the left and right arrow keys to turn it." />
        <svg viewBox="0 0 160 100" aria-hidden="true">
          {shapes.map((p, i) => (
            <polygon key={i} points={p} className={hover === i + 1 ? 'on' : ''}
              onPointerEnter={() => onHover(i + 1)} onPointerLeave={() => onHover(0)}
              onClick={() => dragged.current < 6 && onFloor(i + 1)} />
          ))}
        </svg>
      </div>
      {loaded < FRAMES ? <p className="hint" role="status">Loading views {loaded}/{FRAMES}</p> : !touched && <p className="hint">Drag to turn the building</p>}
    </div>
  );
}

// Looping render over its still: the still stays if motion is reduced or the video is missing.
function Loop({ name, alt }: { name: string; alt: string }) {
  const video = useRef<HTMLVideoElement>(null);
  const [still] = useState(() => window.matchMedia('(prefers-reduced-motion: reduce)').matches);
  const [ready, setReady] = useState(false);
  const [paused, setPaused] = useState(still);
  return (
    <>
      <div className={`stage ${name}`} style={{ animationPlayState: paused ? 'paused' : 'running' }}>
        <img src={`${RENDERS}/stills/${name}_poster.jpg`} alt={alt} />
        <video ref={video} src={`${RENDERS}/loops/${name}.mp4`} muted loop playsInline autoPlay={!still} aria-hidden="true"
          style={{ opacity: ready ? 1 : 0 }} onLoadedData={() => setReady(true)} onPlay={() => setPaused(false)} onPause={() => setPaused(true)} />
      </div>
      {ready && <button className="play" onClick={() => (paused ? video.current?.play() : video.current?.pause())}>{paused ? 'Play' : 'Pause'}</button>}
    </>
  );
}

function FloorView({ floor, unitId, onUnit }: { floor: number; unitId: string; onUnit: (id: string) => void }) {
  const [plan, setPlan] = useState<Plan>({});
  useEffect(() => { fetch(`${RENDERS}/stills/plan.json`).then((r) => r.json()).then(setPlan).catch(() => setPlan({})); }, []);
  return (
    <>
    <img className="blur" src={`${RENDERS}/stills/plan.jpg`} alt="" />
    <div className="stage fit">
      <img src={`${RENDERS}/stills/plan.jpg`} alt={`Cutaway of floor ${floor} with four furnished homes`} />
      <svg viewBox="0 0 160 100" aria-hidden="true">
        {units.filter((u) => u.floor === floor && plan[u.n]).map((u) => {
          const pts = plan[u.n].map(([x, y]) => [x * 160, y * 100]);
          const cx = pts.reduce((s, p) => s + p[0], 0) / pts.length;
          const cy = (Math.min(...pts.map((p) => p[1])) + Math.max(...pts.map((p) => p[1]))) / 2;
          return (
            <g key={u.id} className={`home${u.open ? '' : ' off'}${u.id === unitId ? ' on' : ''}`} onClick={() => u.open && onUnit(u.id)}>
              <polygon points={pts.map((p) => p.join(',')).join(' ')} />
              <g transform={`translate(${80 + (cx - 80) * 0.72} ${cy})`}>
                <rect x={-5} y={-2.4} width={10} height={4.8} rx={2.4} />
                <text textAnchor="middle" dominantBaseline="central">{u.id}</text>
              </g>
            </g>
          );
        })}
      </svg>
    </div>
    </>
  );
}

export default function Resort() {
  const [mode, setMode] = useState<Mode>('building');
  const [floor, setFloor] = useState(8);
  const [hover, setHover] = useState(0);
  const [unitId, setUnitId] = useState('');
  const [tab, setTab] = useState('bed');
  const [note, setNote] = useState('');
  const [ask, setAsk] = useState(false);
  const unit = units.find((u) => u.id === unitId);
  const room = roomTabs.find((r) => r.id === tab)!;

  function go(m: Mode) {
    setMode(m);
    setNote('');
    setAsk(false);
    setHover(0);
  }
  function pickFloor(n: number) {
    setFloor(n);
    setUnitId('');
    go('floor');
  }

  useEffect(() => {
    const onKey = (e: KeyboardEvent) => {
      if (e.key !== 'Escape') return;
      if (ask) return setAsk(false);
      setMode((m) => (m === 'inside' ? 'floor' : 'building'));
    };
    window.addEventListener('keydown', onKey);
    return () => window.removeEventListener('keydown', onKey);
  }, [ask]);

  return (
    <main className="pz">
      <div className="view" key={mode === 'floor' ? `floor${floor}` : mode === 'inside' ? tab : mode}>
        {mode === 'building' && <Turntable hover={hover} onHover={setHover} onFloor={pickFloor} />}
        {mode === 'arrival' && <Loop name="arrival" alt="Arrival court with a fountain in front of the concept tower at sunset" />}
        {mode === 'beach' && <Loop name="beach" alt="Waves rolling onto the beach beside the concept tower at sunset" />}
        {mode === 'floor' && <FloorView floor={floor} unitId={unitId} onUnit={setUnitId} />}
        {mode === 'inside' && <Pano src={`${RENDERS}/rooms/${tab}.jpg`} yaw={room.yaw} spots={room.spots} note={note} onSpot={setNote} />}
      </div>

      <header>
        <nav aria-label="Views">
          <button className={mode !== 'arrival' && mode !== 'beach' ? 'on' : ''} onClick={() => go('building')}>Residences</button>
          <button className={mode === 'arrival' ? 'on' : ''} onClick={() => go('arrival')}>Arrival</button>
          <button className={mode === 'beach' ? 'on' : ''} onClick={() => go('beach')}>Beach</button>
        </nav>
        <h1>Lumnek Bay<small>Fictional resort · concept by Godwin Taningco</small></h1>
        <button className="cta" onClick={() => setAsk(true)}>Book a visit</button>
      </header>

      {(mode === 'building' || mode === 'floor') && (
        <aside className="panel">
          {mode === 'building' ? (
            <>
              <h2>Choose a floor</h2>
              <ul className="floors">
                {Array.from({ length: FLOORS }, (_, i) => FLOORS - i).map((n) => (
                  <li key={n}>
                    <button className={hover === n ? 'on' : ''} aria-label={`Floor ${n}`} onClick={() => pickFloor(n)}
                      onPointerEnter={() => setHover(n)} onPointerLeave={() => setHover(0)} onFocus={() => setHover(n)} onBlur={() => setHover(0)}>
                      <b>{n}</b><span>{units.filter((u) => u.floor === n && u.open).length} open</span>
                    </button>
                  </li>
                ))}
              </ul>
            </>
          ) : (
            <>
              <button className="back" onClick={() => go('building')}>← All floors</button>
              <h2>Floor {floor}</h2>
              <ul className="units">
                {units.filter((u) => u.floor === floor).map((u) => (
                  <li key={u.id}>
                    <button disabled={!u.open} aria-pressed={u.id === unitId} className={u.id === unitId ? 'on' : ''} onClick={() => setUnitId(u.id)}>
                      <b>{u.id}</b><span>{u.type}, {u.size} m²</span><em>{u.open ? `${peso(u.rate)} a night` : 'Reserved'}</em>
                    </button>
                  </li>
                ))}
              </ul>
              {unit && <button className="cta wide" onClick={() => go('inside')}>Tour unit {unit.id}</button>}
            </>
          )}
          <p className="fine">Sample building, units and rates.</p>
        </aside>
      )}

      {mode === 'inside' && unit && (
        <>
          <button className="exit" onClick={() => go('floor')}>← Floor {unit.floor}</button>
          <div className="title"><h2>{room.name}</h2><p>Unit {unit.id}. Drag to look around.</p></div>
          <div className="tabs" role="group" aria-label="Rooms">
            {roomTabs.map((r) => <button key={r.id} className={r.id === tab ? 'on' : ''} aria-pressed={r.id === tab} onClick={() => { setTab(r.id); setNote(''); }}>{r.name}</button>)}
          </div>
        </>
      )}

      {ask && (
        <div className="ask" role="dialog" aria-label="Book a visit">
          <h2>Book a visit</h2>
          <p>{unit ? `Unit ${unit.id}, ${unit.type.toLowerCase()}. ` : ''}This is a concept, so nothing is sent from here.</p>
          <button className="cta" autoFocus onClick={() => setAsk(false)}>Close</button>
        </div>
      )}
    </main>
  );
}
