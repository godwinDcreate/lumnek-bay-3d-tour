import { Suspense, useEffect, useMemo, useRef } from 'react';
import { Canvas, useFrame, useLoader, useThree } from '@react-three/fiber';
import { Html } from '@react-three/drei';
import * as THREE from 'three';

export interface Spot { label: string; u: number; v: number }

const dir = (yaw: number, pitch: number, r = 1) =>
  new THREE.Vector3(-Math.cos(yaw) * Math.cos(pitch), Math.sin(pitch), -Math.sin(yaw) * Math.cos(pitch)).multiplyScalar(r);

function Photo({ src }: { src: string }) {
  const tex = useLoader(THREE.TextureLoader, src);
  const gl = useThree((s) => s.gl);
  const geo = useMemo(() => new THREE.SphereGeometry(20, 96, 48).scale(-1, 1, 1), []);
  useMemo(() => {
    tex.colorSpace = THREE.SRGBColorSpace;
    tex.anisotropy = gl.capabilities.getMaxAnisotropy();
  }, [tex, gl]);
  return <mesh geometry={geo}><meshBasicMaterial map={tex} toneMapped={false} /></mesh>;
}

function Look({ yaw }: { yaw: number }) {
  const { camera, gl, size } = useThree();
  const goal = useRef({ yaw, pitch: -0.1 });
  const now = useRef({ yaw, pitch: -0.1 });

  useEffect(() => {
    const cam = camera as THREE.PerspectiveCamera;
    cam.fov = size.width < size.height ? 82 : 66;
    cam.updateProjectionMatrix();
  }, [camera, size]);

  useEffect(() => {
    const el = gl.domElement;
    let last: [number, number] | null = null;
    const turn = (dx: number, dy: number) => {
      goal.current.yaw += dx;
      goal.current.pitch = THREE.MathUtils.clamp(goal.current.pitch + dy, -1.1, 1.1);
    };
    const down = (e: PointerEvent) => { last = [e.clientX, e.clientY]; el.setPointerCapture(e.pointerId); };
    const move = (e: PointerEvent) => {
      if (!last) return;
      turn(-(e.clientX - last[0]) * 0.0032, (e.clientY - last[1]) * 0.0032);
      last = [e.clientX, e.clientY];
    };
    const up = () => (last = null);
    const key = (e: KeyboardEvent) => {
      if (e.key === 'ArrowLeft') turn(-0.25, 0);
      if (e.key === 'ArrowRight') turn(0.25, 0);
    };
    el.addEventListener('pointerdown', down);
    el.addEventListener('pointermove', move);
    el.addEventListener('pointerup', up);
    el.addEventListener('pointercancel', up);
    window.addEventListener('keydown', key);
    return () => {
      el.removeEventListener('pointerdown', down);
      el.removeEventListener('pointermove', move);
      el.removeEventListener('pointerup', up);
      el.removeEventListener('pointercancel', up);
      window.removeEventListener('keydown', key);
    };
  }, [gl]);

  useFrame((_, dt) => {
    now.current.yaw = THREE.MathUtils.damp(now.current.yaw, goal.current.yaw, 9, dt);
    now.current.pitch = THREE.MathUtils.damp(now.current.pitch, goal.current.pitch, 9, dt);
    camera.lookAt(dir(now.current.yaw, now.current.pitch));
  });
  return null;
}

export default function Pano({ src, yaw, spots, note, onSpot }: { src: string; yaw: number; spots: Spot[]; note: string; onSpot: (s: string) => void }) {
  return (
    <Canvas className="pano" dpr={[1, 2]} camera={{ fov: 66, near: 0.1, far: 50, position: [0, 0, 0] }} flat>
      <Suspense fallback={null}>
        <Photo src={src} />
        {spots.map((s) => (
          <Html key={src + s.label} position={dir((s.u - 0.5) * Math.PI * 2, (0.5 - s.v) * Math.PI, 10)} center zIndexRange={[4, 0]}>
            <button className={`spot${note === s.label ? ' on' : ''}`} aria-label={s.label} onClick={() => onSpot(note === s.label ? '' : s.label)}>
              {note === s.label ? s.label : '+'}
            </button>
          </Html>
        ))}
      </Suspense>
      <Look yaw={yaw} />
    </Canvas>
  );
}
