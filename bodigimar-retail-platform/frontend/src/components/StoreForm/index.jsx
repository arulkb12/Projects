import React, { useState } from 'react';
import Box from '@mui/material/Box';
import Button from '@mui/material/Button';
import CircularProgress from '@mui/material/CircularProgress';
import StoreFormFields from './StoreFormFields';

const REQUIRED = ['retailer_name', 'brand_name', 'store_name', 'strasse', 'stadt', 'postleitzahl', 'bundesland'];

export default function StoreForm({ onSubmit, loading }) {
  const [values, setValues] = useState({ status: 'Aktiv' });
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
    if (values.postleitzahl && !/^\d{5}$/.test(values.postleitzahl)) {
      newErrors.postleitzahl = 'Genau 5 Ziffern erforderlich';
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
      <StoreFormFields values={values} errors={errors} onChange={handleChange} />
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
