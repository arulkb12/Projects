import React, { useState } from 'react';
import Box from '@mui/material/Box';
import Button from '@mui/material/Button';
import CircularProgress from '@mui/material/CircularProgress';
import OfferFormFields from './OfferFormFields';

const REQUIRED = ['retailer_name', 'brand_name', 'angebot_titel', 'produktname', 'regulaerer_preis', 'rabattierter_preis'];

export default function OfferForm({ onSubmit, loading }) {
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
    if (values.regulaerer_preis && parseFloat(values.regulaerer_preis) <= 0) {
      newErrors.regulaerer_preis = 'Muss größer als 0 sein';
    }
    if (values.rabattierter_preis && values.regulaerer_preis &&
        parseFloat(values.rabattierter_preis) >= parseFloat(values.regulaerer_preis)) {
      newErrors.rabattierter_preis = 'Muss kleiner als regulärer Preis sein';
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
      <OfferFormFields values={values} errors={errors} onChange={handleChange} />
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
