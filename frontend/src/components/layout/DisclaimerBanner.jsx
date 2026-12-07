import { Info } from 'lucide-react';

export default function DisclaimerBanner({ text }) {
  return (
    <div className="alert alert-muted" role="note">
      <Info size={18} style={{ flexShrink: 0, marginTop: '2px' }} />
      <span>
        {text ||
          'Informational and educational nutrition insights only. SmartScan AI does not provide medical diagnosis, clinical advice, or treatment. Always verify physical product labels.'}
      </span>
    </div>
  );
}
