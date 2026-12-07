import { AlertTriangle, CheckCircle2, HelpCircle, ShieldAlert } from 'lucide-react';

const CATEGORY_CONFIG = {
  potential_benefit: {
    label: 'Potential Benefit',
    icon: CheckCircle2,
  },
  needs_attention: {
    label: 'Needs Attention',
    icon: AlertTriangle,
  },
  potential_risk: {
    label: 'Potential Risk',
    icon: ShieldAlert,
  },
  insufficient_data: {
    label: 'Insufficient Data',
    icon: HelpCircle,
  },
};

export default function CategoryBadge({ category }) {
  const cfg = CATEGORY_CONFIG[category] || CATEGORY_CONFIG.insufficient_data;
  const Icon = cfg.icon;
  return (
    <span className={`badge badge-${category || 'insufficient_data'}`}>
      <Icon size={14} />
      <span>{cfg.label}</span>
    </span>
  );
}
