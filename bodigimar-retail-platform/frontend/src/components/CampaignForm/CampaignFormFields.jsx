import React from 'react';
import Grid from '@mui/material/Grid';
import TextField from '@mui/material/TextField';
import MenuItem from '@mui/material/MenuItem';
import Chip from '@mui/material/Chip';
import Box from '@mui/material/Box';
import Typography from '@mui/material/Typography';

const BUNDESLAENDER = [
  'Baden-Württemberg', 'Bayern', 'Berlin', 'Brandenburg', 'Bremen',
  'Hamburg', 'Hessen', 'Mecklenburg-Vorpommern', 'Niedersachsen',
  'Nordrhein-Westfalen', 'Rheinland-Pfalz', 'Saarland', 'Sachsen',
  'Sachsen-Anhalt', 'Schleswig-Holstein', 'Thüringen',
];

const DATEITYPEN = ['PDF', 'JPEG', 'PNG'];
const KAMPAGNENZIELE = ['Reichweite', 'Store Visits', 'Brand Awareness', 'Conversion', 'Neukunden'];
const KAMPAGNE_STATUS = ['Aktiv', 'Geplant', 'Abgeschlossen', 'Pausiert'];

const normalizeDateSeparators = (val) => val.replace(/[-/]/g, '.');

export default function CampaignFormFields({ values, errors, onChange }) {
  const handleChange = (e) => {
    const { name, value } = e.target;
    const dateFields = ['kampagne_start', 'kampagne_ende'];
    onChange(name, dateFields.includes(name) ? normalizeDateSeparators(value) : value);
  };

  const selectedRegions = values.zielregionen
    ? values.zielregionen.split(',').map((r) => r.trim()).filter(Boolean)
    : [];

  const toggleRegion = (region) => {
    const set = new Set(selectedRegions);
    if (set.has(region)) set.delete(region);
    else set.add(region);
    onChange('zielregionen', Array.from(set).join(', '));
  };

  return (
    <Grid container spacing={2}>
      {/* Left column */}
      <Grid item xs={12} md={6}>
        <TextField
          fullWidth label="Kampagne ID (auto-generated)" name="kampagne_id"
          value={values.kampagne_id || ''} onChange={handleChange}
          placeholder="KMP-XXXX" helperText="Leave blank to auto-generate"
        />
      </Grid>
      <Grid item xs={12} md={6}>
        <TextField
          fullWidth required label="Retailer Name" name="retailer_name"
          value={values.retailer_name || ''} onChange={handleChange}
          error={!!errors.retailer_name} helperText={errors.retailer_name}
        />
      </Grid>
      <Grid item xs={12} md={6}>
        <TextField
          fullWidth required label="Brand Name" name="brand_name"
          value={values.brand_name || ''} onChange={handleChange}
          error={!!errors.brand_name} helperText={errors.brand_name}
        />
      </Grid>
      <Grid item xs={12} md={6}>
        <TextField
          fullWidth required label="Kampagnen Name" name="kampagnen_name"
          value={values.kampagnen_name || ''} onChange={handleChange}
          error={!!errors.kampagnen_name} helperText={errors.kampagnen_name}
        />
      </Grid>
      <Grid item xs={12} md={6}>
        <TextField
          fullWidth select label="Dateityp" name="dateityp"
          value={values.dateityp || ''} onChange={handleChange}
        >
          <MenuItem value="">– keine –</MenuItem>
          {DATEITYPEN.map((d) => <MenuItem key={d} value={d}>{d}</MenuItem>)}
        </TextField>
      </Grid>
      <Grid item xs={12} md={6}>
        <TextField
          fullWidth label="Seitenanzahl" name="seitenanzahl"
          type="number" value={values.seitenanzahl || ''} onChange={handleChange}
          inputProps={{ min: 1 }}
        />
      </Grid>
      <Grid item xs={12} md={6}>
        <TextField
          fullWidth label="Kampagne Start (DD.MM.YYYY)" name="kampagne_start"
          value={values.kampagne_start || ''} onChange={handleChange}
          placeholder="01.01.2025"
        />
      </Grid>
      <Grid item xs={12} md={6}>
        <TextField
          fullWidth label="Kampagne Ende (DD.MM.YYYY)" name="kampagne_ende"
          value={values.kampagne_ende || ''} onChange={handleChange}
          placeholder="31.01.2025"
        />
      </Grid>

      {/* Zielregionen multi-select chip */}
      <Grid item xs={12}>
        <Typography variant="body2" sx={{ mb: 1, fontWeight: 500 }}>
          Zielregionen (Bundesländer auswählen)
        </Typography>
        <Box sx={{ display: 'flex', flexWrap: 'wrap', gap: 0.5 }}>
          {BUNDESLAENDER.map((bl) => {
            const selected = selectedRegions.includes(bl);
            return (
              <Chip
                key={bl} label={bl} size="small" clickable
                color={selected ? 'primary' : 'default'}
                onClick={() => toggleRegion(bl)}
                sx={{ cursor: 'pointer' }}
              />
            );
          })}
        </Box>
      </Grid>

      {/* Right column */}
      <Grid item xs={12} md={6}>
        <TextField
          fullWidth required label="Budget (EUR)" name="budget_eur"
          type="number" value={values.budget_eur || ''}
          onChange={handleChange} error={!!errors.budget_eur}
          helperText={errors.budget_eur} inputProps={{ min: 1 }}
        />
      </Grid>
      <Grid item xs={12} md={6}>
        <TextField
          fullWidth select label="Kampagnenziel" name="kampagnenziel"
          value={values.kampagnenziel || ''} onChange={handleChange}
        >
          <MenuItem value="">– kein –</MenuItem>
          {KAMPAGNENZIELE.map((z) => <MenuItem key={z} value={z}>{z}</MenuItem>)}
        </TextField>
      </Grid>
      <Grid item xs={12} md={6}>
        <TextField
          fullWidth label="Reichweite Ziel" name="reichweite_ziel"
          value={values.reichweite_ziel || ''} onChange={handleChange}
          placeholder="z.B. 500.000 Haushalte"
        />
      </Grid>
      <Grid item xs={12} md={6}>
        <TextField
          fullWidth label="Angebote Verlinkt" name="angebote_verlinkt"
          type="number" value={values.angebote_verlinkt || ''} onChange={handleChange}
          inputProps={{ min: 0 }}
        />
      </Grid>
      <Grid item xs={12} md={6}>
        <TextField
          fullWidth select label="Status" name="status"
          value={values.status || ''} onChange={handleChange}
        >
          <MenuItem value="">– kein –</MenuItem>
          {KAMPAGNE_STATUS.map((s) => <MenuItem key={s} value={s}>{s}</MenuItem>)}
        </TextField>
      </Grid>
      <Grid item xs={12} md={6}>
        <TextField
          fullWidth label="Erstellt Von (E-Mail)" name="erstellt_von"
          type="email" value={values.erstellt_von || ''} onChange={handleChange}
        />
      </Grid>
    </Grid>
  );
}
