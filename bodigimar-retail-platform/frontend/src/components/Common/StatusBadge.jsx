import React from 'react';
import Chip from '@mui/material/Chip';

const STATUS_CONFIG = {
  pending: { label: 'Pending', color: 'default' },
  processing: { label: 'Processing', color: 'primary' },
  processing_intake: { label: 'Processing', color: 'primary' },
  processing_validation: { label: 'Validating', color: 'primary' },
  processing_update: { label: 'Updating DB', color: 'primary' },
  processing_email: { label: 'Sending Email', color: 'primary' },
  completed: { label: 'Completed', color: 'success' },
  failed: { label: 'Failed', color: 'error' },
};

export default function StatusBadge({ status }) {
  const config = STATUS_CONFIG[status] || { label: status, color: 'default' };
  return (
    <Chip
      label={config.label}
      color={config.color}
      size="small"
      sx={{ fontWeight: 500, fontSize: '0.75rem' }}
    />
  );
}
