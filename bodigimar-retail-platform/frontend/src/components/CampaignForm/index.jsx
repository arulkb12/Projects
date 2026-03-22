import React, { useState } from 'react';
import Box from '@mui/material/Box';
import Button from '@mui/material/Button';
import CircularProgress from '@mui/material/CircularProgress';
import CampaignFormFields from './CampaignFormFields';

const REQUIRED = ['retailer_name', 'brand_name', 'kampagnen_name', 'budget_eur'];

export default function CampaignForm({ onSubmit, loading }) {
  const [values, setValues] = useState({});
  const [errors, setErrors] = useState({});

  const handleChange = (name, value) => {
    setValues((prev) => ({ ...prev, [name]: value }));
    if (errors[name]) setErrors((prev) => ({ ...prev, [name]: null }));
  };

  const validate = () => {
    const newErrors = {};
    REQUIRED.forEach((field) => {
      if (!values[field]) newErrors[field] = 'Pflichtfeld';
    });
    if (values.budget_eur && parseInt(values.budget_eur) <= 0) {
      newErrors.budget_eur = 'Budget muss größer als 0 sein';
    }
    setErrors(newErrors);
    return Object.keys(newErrors).length === 0;
  };

  const handleSubmit = (e) => {
    e.preventDefault();
    if (validate()) onSubmit(values);
  };

  return (
    <Box component="form" onSubmit={handleSubmit}>
      <CampaignFormFields values={values} errors={errors} onChange={handleChange} />
      <Box sx={{ mt: 3, display: 'flex', justifyContent: 'flex-end' }}>
        <Button
          type="submit" variant="contained" size="large" disabled={loading}
          startIcon={loading ? <CircularProgress size={18} color="inherit" /> : null}
        >
          {loading ? 'Wird verarbeitet...' : 'Daten einreichen'}
        </Button>
      </Box>
    </Box>
  );
}
