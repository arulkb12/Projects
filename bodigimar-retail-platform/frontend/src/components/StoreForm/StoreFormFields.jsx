import React from 'react';
import Grid from '@mui/material/Grid';
import TextField from '@mui/material/TextField';
import MenuItem from '@mui/material/MenuItem';

const BUNDESLAENDER = [
  'Baden-Württemberg', 'Bayern', 'Berlin', 'Brandenburg', 'Bremen',
  'Hamburg', 'Hessen', 'Mecklenburg-Vorpommern', 'Niedersachsen',
  'Nordrhein-Westfalen', 'Rheinland-Pfalz', 'Saarland', 'Sachsen',
  'Sachsen-Anhalt', 'Schleswig-Holstein', 'Thüringen',
];

const STORE_KATEGORIEN = ['Lebensmittel', 'Elektronik', 'Mode', 'Drogerie', 'Baumarkt', 'Sport', 'Möbel', 'Sonstige'];
const STORE_FORMATE = ['Hypermarkt', 'Supermarkt', 'Discounter', 'Fachmarkt', 'Convenience', 'Online'];
const STORE_GROESSEN = ['Klein', 'Mittel', 'Gross'];

export default function StoreFormFields({ values, errors, onChange }) {
  const handleChange = (e) => {
    onChange(e.target.name, e.target.value);
  };

  return (
    <Grid container spacing={2}>
      {/* Left column */}
      <Grid item xs={12} md={6}>
        <TextField
          fullWidth label="Store ID (auto-generated)" name="store_id"
          value={values.store_id || ''} onChange={handleChange}
          placeholder="STR-XXXX" helperText="Leave blank to auto-generate"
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
          fullWidth required label="Store Name" name="store_name"
          value={values.store_name || ''} onChange={handleChange}
          error={!!errors.store_name} helperText={errors.store_name}
        />
      </Grid>
      <Grid item xs={12} md={6}>
        <TextField
          fullWidth required label="Strasse" name="strasse"
          value={values.strasse || ''} onChange={handleChange}
          error={!!errors.strasse} helperText={errors.strasse}
        />
      </Grid>
      <Grid item xs={12} md={6}>
        <TextField
          fullWidth required label="Stadt" name="stadt"
          value={values.stadt || ''} onChange={handleChange}
          error={!!errors.stadt} helperText={errors.stadt}
        />
      </Grid>
      <Grid item xs={12} md={6}>
        <TextField
          fullWidth required label="Postleitzahl" name="postleitzahl"
          value={values.postleitzahl || ''} onChange={handleChange}
          error={!!errors.postleitzahl} helperText={errors.postleitzahl || '5-digit German postal code'}
          inputProps={{ maxLength: 5 }}
        />
      </Grid>
      <Grid item xs={12} md={6}>
        <TextField
          fullWidth required select label="Bundesland" name="bundesland"
          value={values.bundesland || ''} onChange={handleChange}
          error={!!errors.bundesland} helperText={errors.bundesland}
        >
          {BUNDESLAENDER.map((bl) => (
            <MenuItem key={bl} value={bl}>{bl}</MenuItem>
          ))}
        </TextField>
      </Grid>

      {/* Right column */}
      <Grid item xs={12} md={6}>
        <TextField
          fullWidth label="GPS Breitengrad (Lat)" name="gps_breitengrad"
          type="number" value={values.gps_breitengrad || ''}
          onChange={handleChange} helperText="Valid range: 47.0 – 55.5 (Germany)"
          inputProps={{ step: 0.0001 }}
        />
      </Grid>
      <Grid item xs={12} md={6}>
        <TextField
          fullWidth label="GPS Laengengrad (Lon)" name="gps_laengengrad"
          type="number" value={values.gps_laengengrad || ''}
          onChange={handleChange} helperText="Valid range: 5.5 – 15.5 (Germany)"
          inputProps={{ step: 0.0001 }}
        />
      </Grid>
      <Grid item xs={12} md={6}>
        <TextField
          fullWidth label="Öffnungszeiten" name="oeffnungszeiten"
          value={values.oeffnungszeiten || ''} onChange={handleChange}
          placeholder="Mo-Fr 08:00-20:00, Sa 09:00-18:00"
        />
      </Grid>
      <Grid item xs={12} md={6}>
        <TextField
          fullWidth label="Telefonnummer" name="telefonnummer"
          value={values.telefonnummer || ''} onChange={handleChange}
        />
      </Grid>
      <Grid item xs={12} md={6}>
        <TextField
          fullWidth select label="Store Kategorie" name="store_kategorie"
          value={values.store_kategorie || ''} onChange={handleChange}
        >
          <MenuItem value="">– keine –</MenuItem>
          {STORE_KATEGORIEN.map((k) => <MenuItem key={k} value={k}>{k}</MenuItem>)}
        </TextField>
      </Grid>
      <Grid item xs={12} md={6}>
        <TextField
          fullWidth select label="Store Format" name="store_format"
          value={values.store_format || ''} onChange={handleChange}
        >
          <MenuItem value="">– keine –</MenuItem>
          {STORE_FORMATE.map((f) => <MenuItem key={f} value={f}>{f}</MenuItem>)}
        </TextField>
      </Grid>
      <Grid item xs={12} md={6}>
        <TextField
          fullWidth label="Einzugsgebiet (km)" name="einzugsgebiet_km"
          type="number" value={values.einzugsgebiet_km || ''}
          onChange={handleChange} inputProps={{ min: 0 }}
        />
      </Grid>
      <Grid item xs={12} md={6}>
        <TextField
          fullWidth select label="Store Grösse" name="store_groesse"
          value={values.store_groesse || ''} onChange={handleChange}
        >
          <MenuItem value="">– keine –</MenuItem>
          {STORE_GROESSEN.map((g) => <MenuItem key={g} value={g}>{g}</MenuItem>)}
        </TextField>
      </Grid>
      <Grid item xs={12} md={6}>
        <TextField
          fullWidth select label="Status" name="status"
          value={values.status || 'Aktiv'} onChange={handleChange}
        >
          <MenuItem value="Aktiv">Aktiv</MenuItem>
          <MenuItem value="Inaktiv">Inaktiv</MenuItem>
        </TextField>
      </Grid>
    </Grid>
  );
}
