import { useEffect, useState } from 'react';
import QRCode from 'qrcode';

/** QR Code gerado localmente (sem serviços externos). */
export function Qr({ text, size = 240, dark = '#111', light = '#fff' }: { text: string; size?: number; dark?: string; light?: string }) {
  const [svg, setSvg] = useState('');
  const [err, setErr] = useState(false);
  useEffect(() => {
    let alive = true;
    QRCode.toString(text, { type: 'svg', margin: 1, errorCorrectionLevel: 'M', color: { dark, light } })
      .then((s) => alive && setSvg(s))
      .catch(() => alive && setErr(true));
    return () => {
      alive = false;
    };
  }, [text, dark, light]);
  if (err) return <div className="qr-error">Não foi possível gerar o QR Code.</div>;
  return <div className="qr" style={{ width: size, height: size }} dangerouslySetInnerHTML={{ __html: svg }} role="img" aria-label="QR Code" />;
}
