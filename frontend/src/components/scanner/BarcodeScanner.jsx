import { useEffect, useRef, useState } from 'react';
import { BrowserMultiFormatReader } from '@zxing/browser';
import { Camera, CameraOff, Loader2, Search } from 'lucide-react';

export default function BarcodeScanner({ onBarcodeDetected, loading }) {
  const [manualCode, setManualCode] = useState('');
  const [cameraActive, setCameraActive] = useState(false);
  const [cameraError, setCameraError] = useState('');
  const videoRef = useRef(null);
  const controlsRef = useRef(null);

  const cameraSupported =
    typeof navigator !== 'undefined' &&
    Boolean(navigator.mediaDevices && navigator.mediaDevices.getUserMedia);

  const stopCamera = () => {
    if (controlsRef.current) {
      controlsRef.current.stop();
      controlsRef.current = null;
    }
    setCameraActive(false);
  };

  useEffect(() => {
    return () => {
      if (controlsRef.current) {
        controlsRef.current.stop();
        controlsRef.current = null;
      }
    };
  }, []);

  const startCamera = async () => {
    setCameraError('');
    if (!cameraSupported) {
      setCameraError('Camera access is not supported in this browser.');
      return;
    }

    try {
      setCameraActive(true);
      const reader = new BrowserMultiFormatReader();
      controlsRef.current = await reader.decodeFromVideoDevice(
        undefined,
        videoRef.current,
        (result) => {
          if (result) {
            const code = result.getText().trim();
            stopCamera();
            setManualCode(code);
            onBarcodeDetected(code);
          }
        }
      );
    } catch (err) {
      stopCamera();
      setCameraError(
        err?.message || 'Unable to access camera. Check browser permissions or enter barcode manually.'
      );
    }
  };

  const handleManualSubmit = (e) => {
    e.preventDefault();
    setCameraError('');
    const trimmed = manualCode.trim();
    if (!/^\d{8,14}$/.test(trimmed)) {
      setCameraError('Please enter a valid 8 to 14 digit numeric barcode.');
      return;
    }
    onBarcodeDetected(trimmed);
  };

  return (
    <div className="card" style={{ display: 'flex', flexDirection: 'column', gap: '16px' }}>
      <div>
        <h3 style={{ fontSize: '1.1rem' }}>Barcode Scanner</h3>
        <p style={{ fontSize: '0.86rem', color: 'var(--text-muted)' }}>
          Enter an 8–14 digit barcode manually or scan using your device camera.
        </p>
      </div>

      <form onSubmit={handleManualSubmit} style={{ display: 'flex', gap: '10px', flexWrap: 'wrap' }}>
        <input
          type="text"
          className="input"
          placeholder="e.g. 737628064502 or 8901234567890"
          value={manualCode}
          onChange={(e) => setManualCode(e.target.value)}
          disabled={loading}
          style={{ flex: 1, minWidth: 200 }}
          aria-label="Product barcode"
        />
        <button type="submit" className="btn btn-primary" disabled={loading || !manualCode.trim()}>
          {loading ? <Loader2 size={17} className="spinner" /> : <Search size={17} />}
          <span>{loading ? 'Analyzing...' : 'Analyze Barcode'}</span>
        </button>
      </form>

      <div style={{ display: 'flex', alignItems: 'center', gap: '10px', flexWrap: 'wrap' }}>
        {!cameraActive ? (
          <button
            type="button"
            className="btn btn-secondary"
            onClick={startCamera}
            disabled={loading || !cameraSupported}
          >
            <Camera size={17} />
            <span>{cameraSupported ? 'Start Camera Scan' : 'Camera Unsupported'}</span>
          </button>
        ) : (
          <button type="button" className="btn btn-outline" onClick={stopCamera}>
            <CameraOff size={17} />
            <span>Stop Camera</span>
          </button>
        )}
      </div>

      {cameraError && <div className="alert alert-warning">{cameraError}</div>}

      <div
        style={{
          display: cameraActive ? 'block' : 'none',
          borderRadius: '12px',
          overflow: 'hidden',
          border: '1px solid var(--border-light)',
          background: '#000',
        }}
      >
        <video
          ref={videoRef}
          style={{ width: '100%', maxHeight: 300, objectFit: 'cover', display: 'block' }}
          muted
          playsInline
        />
      </div>
    </div>
  );
}
