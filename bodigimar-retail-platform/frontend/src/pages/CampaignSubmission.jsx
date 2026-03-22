import React, { useState, useCallback } from 'react';
import Box from '@mui/material/Box';
import Typography from '@mui/material/Typography';
import Paper from '@mui/material/Paper';
import Alert from '@mui/material/Alert';
import CampaignForm from '../components/CampaignForm';
import AgentProgressTracker from '../components/Common/AgentProgressTracker';
import { submitCampaign } from '../api/client';

export default function CampaignSubmission() {
  const [loading, setLoading] = useState(false);
  const [jobId, setJobId] = useState(null);
  const [result, setResult] = useState(null);
  const [error, setError] = useState(null);

  const handleSubmit = async (data) => {
    setLoading(true);
    setError(null);
    setResult(null);
    try {
      const response = await submitCampaign(data);
      setJobId(response.job_id);
    } catch (e) {
      setError('Submission failed. Please try again.');
    } finally {
      setLoading(false);
    }
  };

  const handleComplete = useCallback(() => setResult('success'), []);
  const handleFailed = useCallback(() => setResult('failed'), []);

  return (
    <Box>
      <Typography variant="h5" sx={{ mb: 3, fontWeight: 700 }}>Campaign Data Submission</Typography>

      <Paper sx={{ p: 3 }}>
        <CampaignForm onSubmit={handleSubmit} loading={loading} />
      </Paper>

      {error && <Alert severity="error" sx={{ mt: 2 }}>{error}</Alert>}

      {jobId && (
        <AgentProgressTracker jobId={jobId} onComplete={handleComplete} onFailed={handleFailed} />
      )}

      {result === 'success' && (
        <Alert severity="success" sx={{ mt: 2 }}>
          Daten erfolgreich gespeichert. E-Mail an Bodigimar-Team gesendet.
        </Alert>
      )}
      {result === 'failed' && (
        <Alert severity="error" sx={{ mt: 2 }}>
          Verarbeitung fehlgeschlagen. Bitte überprüfen Sie die Daten und versuchen Sie es erneut.
        </Alert>
      )}
    </Box>
  );
}
