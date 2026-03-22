import React, { useEffect, useState } from 'react';
import Grid from '@mui/material/Grid';
import TextField from '@mui/material/TextField';
import MenuItem from '@mui/material/MenuItem';
import { getStores } from '../../api/client';

const KATEGORIEN = {
  'Lebensmittel': ['Obst & Gemüse', 'Fleisch & Wurst', 'Milchprodukte', 'Backwaren', 'Getränke', 'Tiefkühl'],
  'Elektronik': ['Smartphones', 'Laptops', 'TV & Audio', 'Haushaltsgeräte', 'Zubehör'],
  'Mode': ['Damen', 'Herren', 'Kinder', 'Schuhe', 'Accessoires'],
  'Drogerie': ['Körperpflege', 'Reinigung', 'Baby', 'Gesundheit'],
  'Sonstige': ['Diverses'],
};

const LAGERSTATUS = ['Verfuegbar', 'Begrenzt', 'Ausverkauft'];

export default function OfferFormFields({ values, errors, onChange }) {
  const [stores, setStores] = useState([]);
  const [subKategorien, setSubKategorien] = useState([]);

  useEffect(() => {
    getStores(1, 100).then((d) => setStores(d.items || [])).catch(() => {});
  }, []);

  useEffect(() => {
    if (values.hauptkategorie) {
      setSubKategorien(KATEGORIEN[values.hauptkategorie] || []);
    }
  }, [values.hauptkategorie]);

  const normalizeDateSeparators = (val) => val.replace(/[-/]/g, '.');

  const handleChange = (e) => {
    const { name, value } = e.target;
    const dateFields = ['gueltig_von', 'gueltig_bis'];
    const normalized = dateFields.includes(name) ? normalizeDateSeparators(value) : value;
    onChange(name, normalized);

    if (name === 'regulaerer_preis' || name === 'rabattierter_preis') {
      const reg = name === 'regulaerer_preis' ? parseFloat(value) : parseFloat(values.regulaerer_preis);
      const disc = name === 'rabattierter_preis' ? parseFloat(value) : parseFloat(values.rabattierter_preis);
      if (reg > 0 && disc >= 0 && disc < reg) {
        const pct = (((reg - disc) / reg) * 100).toFixed(0) + '%';
        onChange('rabatt_prozent', pct);
      }
    }
  };

  return (
    <Grid container spacing={2}>
      <Grid item xs={12} md={6}>
        <TextField
          fullWidth label="Angebot ID (auto-generated)" name="angebot_id"
          value={values.angebot_id || ''} onChange={handleChange}
          placeholder="ANG-XXXX" helperText="Leave blank to auto-generate"
        />
      </Grid>
      <Grid item xs={12} md={6}>
        <TextField
          fullWidth select label="Store ID" name="store_id"
          value={values.store_id || ''} onChange={handleChange}
        >
          <MenuItem value="">– kein Store –</MenuItem>
          {stores.map((s) => (
            <MenuItem key={s.store_id} value={s.store_id}>
              {s.store_id} – {s.store_name}
            </MenuItem>
          ))}
        </TextField>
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
          fullWidth required label="Angebot Titel" name="angebot_titel"
          value={values.angebot_titel || ''} onChange={handleChange}
          error={!!errors.angebot_titel} helperText={errors.angebot_titel}
        />
      </Grid>
      <Grid item xs={12} md={6}>
        <TextField
          fullWidth required label="Produktname" name="produktname"
          value={values.produktname || ''} onChange={handleChange}
          error={!!errors.produktname} helperText={errors.produktname}
        />
      </Grid>
      <Grid item xs={12}>
        <TextField
          fullWidth multiline rows={3} label="Produktbeschreibung" name="produktbeschreibung"
          value={values.produktbeschreibung || ''} onChange={handleChange}
        />
      </Grid>

      {/* Right column fields */}
      <Grid item xs={12} md={6}>
        <TextField
          fullWidth select label="Hauptkategorie" name="hauptkategorie"
          value={values.hauptkategorie || ''} onChange={handleChange}
        >
          <MenuItem value="">– keine –</MenuItem>
          {Object.keys(KATEGORIEN).map((k) => <MenuItem key={k} value={k}>{k}</MenuItem>)}
        </TextField>
      </Grid>
      <Grid item xs={12} md={6}>
        <TextField
          fullWidth select label="Unterkategorie" name="unterkategorie"
          value={values.unterkategorie || ''} onChange={handleChange}
          disabled={!values.hauptkategorie}
        >
          <MenuItem value="">– keine –</MenuItem>
          {subKategorien.map((k) => <MenuItem key={k} value={k}>{k}</MenuItem>)}
        </TextField>
      </Grid>
      <Grid item xs={12} md={4}>
        <TextField
          fullWidth required label="Regulärer Preis (EUR)" name="regulaerer_preis"
          type="number" value={values.regulaerer_preis || ''}
          onChange={handleChange} error={!!errors.regulaerer_preis}
          helperText={errors.regulaerer_preis} inputProps={{ min: 0, step: 0.01 }}
        />
      </Grid>
      <Grid item xs={12} md={4}>
        <TextField
          fullWidth required label="Rabattierter Preis (EUR)" name="rabattierter_preis"
          type="number" value={values.rabattierter_preis || ''}
          onChange={handleChange} error={!!errors.rabattierter_preis}
          helperText={errors.rabattierter_preis} inputProps={{ min: 0, step: 0.01 }}
        />
      </Grid>
      <Grid item xs={12} md={4}>
        <TextField
          fullWidth label="Rabatt %" name="rabatt_prozent"
          value={values.rabatt_prozent || ''} InputProps={{ readOnly: true }}
          helperText="Auto-berechnet"
        />
      </Grid>
      <Grid item xs={12} md={6}>
        <TextField
          fullWidth label="Gültig Von (DD.MM.YYYY)" name="gueltig_von"
          value={values.gueltig_von || ''} onChange={handleChange}
          placeholder="01.01.2025"
        />
      </Grid>
      <Grid item xs={12} md={6}>
        <TextField
          fullWidth label="Gültig Bis (DD.MM.YYYY)" name="gueltig_bis"
          value={values.gueltig_bis || ''} onChange={handleChange}
          placeholder="31.01.2025"
        />
      </Grid>
      <Grid item xs={12} md={6}>
        <TextField
          fullWidth label="Store Verfügbarkeit" name="store_verfuegbarkeit"
          value={values.store_verfuegbarkeit || ''} onChange={handleChange}
        />
      </Grid>
      <Grid item xs={12} md={6}>
        <TextField
          fullWidth select label="Lagerstatus" name="lagerstatus"
          value={values.lagerstatus || ''} onChange={handleChange}
        >
          <MenuItem value="">– kein –</MenuItem>
          {LAGERSTATUS.map((l) => <MenuItem key={l} value={l}>{l}</MenuItem>)}
        </TextField>
      </Grid>
      <Grid item xs={12} md={4}>
        <TextField fullWidth label="EAN" name="ean" value={values.ean || ''} onChange={handleChange} />
      </Grid>
      <Grid item xs={12} md={4}>
        <TextField fullWidth label="SKU" name="sku" value={values.sku || ''} onChange={handleChange} />
      </Grid>
      <Grid item xs={12} md={4}>
        <TextField
          fullWidth label="Flyer Seite" name="flyer_seite"
          type="number" value={values.flyer_seite || ''} onChange={handleChange}
          inputProps={{ min: 1 }}
        />
      </Grid>
    </Grid>
  );
}
