import React, { useEffect, useState, useCallback, useRef } from 'react';
import Box from '@mui/material/Box';
import Typography from '@mui/material/Typography';
import Paper from '@mui/material/Paper';
import CircularProgress from '@mui/material/CircularProgress';
import CheckCircleIcon from '@mui/icons-material/CheckCircle';
import CancelIcon from '@mui/icons-material/Cancel';
import RadioButtonUncheckedIcon from '@mui/icons-material/RadioButtonUnchecked';
import { getJobStatus } from '../../api/client';

const STEPS = [
  { key: 'intake', label: 'Intake Agent', description: 'Parsing submission data...' },
  { key: 'validator', label: 'Validator Agent', description: 'Checking business rules...' },
  { key: 'updater', label: 'Updater Agent', description: 'Writing to database...' },
  { key: 'email', label: 'Email Agent', description: 'Sending notification...' },
];

function getStepStates(status) {
  switch (status) {
    case 'pending':
      return ['waiting', 'waiting', 'waiting', 'waiting'];
    case 'processing_intake':
      return ['active', 'waiting', 'waiting', 'waiting'];
    case 'processing_validation':
      return ['complete', 'active', 'waiting', 'waiting'];
    case 'processing_update':
      return ['complete', 'complete', 'active', 'waiting'];
    case 'processing_email':
      return ['complete', 'complete', 'complete', 'active'];
    case 'completed':
      return ['complete', 'complete', 'complete', 'complete'];
    case 'failed':
      return ['complete', 'complete', 'failed', 'waiting'];
    default:
      return ['waiting', 'waiting', 'waiting', 'waiting'];
  }
}

function StepIcon({ state }) {
  if (state === 'active') return <CircularProgress size={20} />;
  if (state === 'complete') return <CheckCircleIcon sx={{ color: '#2E7D32', fontSize: 20 }} />;
  if (state === 'failed') return <CancelIcon sx={{ color: '#C62828', fontSize: 20 }} />;
  return <RadioButtonUncheckedIcon sx={{ color: '#bbb', fontSize: 20 }} />;
}

function stepLabel(state) {
  if (state === 'active') return 'IN PROGRESS';
  if (state === 'complete') return 'DONE';
  if (state === 'failed') return 'FAILED';
  return 'WAITING';
}

function stepColor(state) {
  if (state === 'active') return 'primary.main';
  if (state === 'complete') return 'success.main';
  if (state === 'failed') return 'error.main';
  return '#bbb';
}

export default function AgentProgressTracker({ jobId, onComplete, onFailed }) {
  const [status, setStatus] = useState('pending');
  const [error, setError] = useState(null);
  const statusRef = useRef('pending');
  const onCompleteRef = useRef(onComplete);
  const onFailedRef = useRef(onFailed);

  useEffect(() => { onCompleteRef.current = onComplete; }, [onComplete]);
  useEffect(() => { onFailedRef.current = onFailed; }, [onFailed]);

  const poll = useCallback(async () => {
    try {
      const data = await getJobStatus(jobId);
      statusRef.current = data.status;
      setStatus(data.status);
      if (data.status === 'completed') {
        onCompleteRef.current && onCompleteRef.current(data);
      } else if (data.status === 'failed') {
        onFailedRef.current && onFailedRef.current(data);
      }
    } catch (e) {
      setError('Failed to fetch job status');
    }
  }, [jobId]);

  useEffect(() => {
    if (!jobId) return;
    const terminal = ['completed', 'failed'];
    poll().catch(() => {});
    if (terminal.includes(statusRef.current)) return;
    const interval = setInterval(() => {
      if (terminal.includes(statusRef.current)) {
        clearInterval(interval);
        return;
      }
      poll().catch(() => {});
    }, 3000);
    return () => clearInterval(interval);
  }, [jobId, poll]);

  const stepStates = getStepStates(status);

  return (
    <Paper variant="outlined" sx={{ p: 3, mt: 2 }}>
      <Typography variant="subtitle1" sx={{ fontWeight: 700, mb: 2, color: '#2C5F8A' }}>
        Bodigimar Agent Pipeline
      </Typography>
      <Box sx={{ borderBottom: '1px solid #e0e0e0', mb: 2 }} />

      {STEPS.map((step, i) => (
        <Box
          key={step.key}
          sx={{
            display: 'flex',
            alignItems: 'center',
            gap: 2,
            py: 1,
            px: 1,
            borderRadius: 1,
            backgroundColor: stepStates[i] === 'active' ? 'rgba(44,95,138,0.06)' : 'transparent',
          }}
        >
          <StepIcon state={stepStates[i]} />
          <Box sx={{ flexGrow: 1 }}>
            <Typography variant="body2" sx={{ fontWeight: 600 }}>
              {step.label}
            </Typography>
            <Typography variant="caption" sx={{ color: '#888' }}>
              {step.description}
            </Typography>
          </Box>
          <Typography
            variant="caption"
            sx={{ fontWeight: 700, color: stepColor(stepStates[i]), minWidth: 80, textAlign: 'right' }}
          >
            {stepLabel(stepStates[i])}
          </Typography>
        </Box>
      ))}

      {error && (
        <Typography variant="caption" color="error" sx={{ mt: 1, display: 'block' }}>
          {error}
        </Typography>
      )}
    </Paper>
  );
}
