import { joinMesa } from '../services/mesa';
import { useEffect, useRef, useState } from 'react';
import { Eye, EyeOff, LogIn } from 'lucide-react';
import { BrandLockup, ValleyIllustration } from '../components/Brand';
import { masterKeyFromPin, verifyPin } from '../services/vault';
import type { PublicProfile } from '../types';

export interface LoginResult {
  profile: PublicProfile;
  remember: boolean;
  masterKey?: string;
}

/** Tela de acesso imersiva da pousada (PIN de 4 dígitos). */
export function Login({ onLogin, pendingLabel }: { onLogin: (r: LoginResult) => void; pendingLabel?: string }) {
  const [pin, setPin] = useState('');
  const [show, setShow] = useState(false);
  const [remember, setRemember] = useState(true);
  const [error, setError] = useState('');
  const [busy, setBusy] = useState(false);
  const [fails, setFails] = useState(0);
  const inputRef = useRef<HTMLInputElement>(null);

  useEffect(() => {
    inputRef.current?.focus();
  }, []);

  async function submit(value = pin) {
    if (busy) return;
    if (!/^\d{4}$/.test(value)) {
      setError('O código de acesso possui 4 dígitos.');
      return;
    }
    setBusy(true);
    setError('');
    try {
      if (fails >= 5) await new Promise((r) => setTimeout(r, 1500));
      const profile = await verifyPin(value);
      if (!profile) {
        setFails((f) => f + 1);
        setError('Código não reconhecido. Confira com a recepção.');
        setPin('');
        inputRef.current?.focus();
        return;
      }
      const masterKey = profile.id === 'mestre' ? await masterKeyFromPin(value) : undefined;
      void joinMesa(profile.id, value);
      onLogin({ profile, remember, masterKey });
    } catch {
      setError('Não foi possível validar o acesso neste navegador.');
    } finally {
      setBusy(false);
    }
  }

  function onChange(v: string) {
    const digits = v.replace(/\D/g, '').slice(0, 4);
    setPin(digits);
    setError('');
    if (digits.length === 4) void submit(digits);
  }

  return (
    <div className="login">
      <div className="login-hero">
        <ValleyIllustration />
      </div>
      <main className="login-card">
        <BrandLockup />
        <h1 className="login-title">Bem-vindo à Pousada Vale do Cedro.</h1>
        <p className="login-sub">Informe seu código de acesso.</p>
        {pendingLabel && <p className="login-pending">{pendingLabel}</p>}
        <form
          onSubmit={(e) => {
            e.preventDefault();
            void submit();
          }}
        >
          <label className="pin-wrap" htmlFor="pin">
            <span className="sr-only">Código de acesso de 4 dígitos</span>
            <input
              id="pin"
              ref={inputRef}
              className="pin-input"
              type={show ? 'text' : 'password'}
              inputMode="numeric"
              pattern="[0-9]*"
              autoComplete="one-time-code"
              maxLength={4}
              value={pin}
              onChange={(e) => onChange(e.target.value)}
              onPaste={(e) => {
                e.preventDefault();
                onChange(e.clipboardData.getData('text'));
              }}
              aria-invalid={!!error}
              aria-describedby="pin-error"
              disabled={busy}
            />
            <div className="pin-boxes" aria-hidden="true">
              {[0, 1, 2, 3].map((i) => (
                <div key={i} className={`pin-box ${i === pin.length ? 'active' : ''} ${pin[i] ? 'filled' : ''}`}>
                  {pin[i] ? (show ? pin[i] : '•') : ''}
                </div>
              ))}
            </div>
          </label>
          <div className="login-opts">
            <button type="button" className="link-btn" onClick={() => setShow((s) => !s)}>
              {show ? <EyeOff size={16} /> : <Eye size={16} />} {show ? 'Ocultar' : 'Mostrar'} código
            </button>
            <label className="check">
              <input type="checkbox" checked={remember} onChange={(e) => setRemember(e.target.checked)} /> Lembrar neste aparelho
            </label>
          </div>
          <p id="pin-error" className="login-error" role="alert">
            {error}
          </p>
          <button className="btn btn-gold btn-block" type="submit" disabled={busy || pin.length !== 4}>
            <LogIn size={18} /> {busy ? 'Verificando…' : 'Entrar'}
          </button>
        </form>
        <p className="login-foot">Recepção 24 horas · Wi-Fi: ValeDoCedro_Hospedes</p>
      </main>
    </div>
  );
}
