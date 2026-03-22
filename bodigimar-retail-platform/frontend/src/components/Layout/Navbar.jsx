import React, { useEffect, useState } from 'react';
import { useLocation } from 'react-router-dom';
import AppBar from '@mui/material/AppBar';
import Toolbar from '@mui/material/Toolbar';
import Typography from '@mui/material/Typography';
import Box from '@mui/material/Box';
import { getHealth } from '../../api/client';

const PAGE_TITLES = {
  '/': 'Dashboard',
  '/store': 'Store Data Submission',
  '/offer': 'Offer Data Submission',
  '/campaign': 'Campaign Data Submission',
  '/history': 'Submission History',
};

export default function Navbar() {
  const location = useLocation();
  const [online, setOnline] = useState(false);
  const pageTitle = PAGE_TITLES[location.pathname] || 'Bodigimar Retail Portal';

  useEffect(() => {
    getHealth()
      .then((data) => setOnline(data.status === 'ok'))
      .catch(() => setOnline(false));
  }, []);

  return (
    <AppBar
      position="fixed"
      elevation={1}
      sx={{
        backgroundColor: '#fff',
        color: '#2C5F8A',
        zIndex: (theme) => theme.zIndex.drawer + 1,
        height: 64,
        justifyContent: 'center',
      }}
    >
      <Toolbar sx={{ height: 64, minHeight: '64px !important' }}>
        {/* Logo */}
        <Box sx={{ minWidth: 200 }}>
          <Typography
            variant="h6"
            sx={{ fontWeight: 800, color: '#2C5F8A', lineHeight: 1.1 }}
          >
            Bodigimar
          </Typography>
          <Typography variant="caption" sx={{ color: '#888', fontSize: '0.7rem' }}>
            Retail Portal
          </Typography>
        </Box>

        {/* Page title */}
        <Box sx={{ flexGrow: 1, textAlign: 'center' }}>
          <Typography variant="subtitle1" sx={{ fontWeight: 600, color: '#333' }}>
            {pageTitle}
          </Typography>
        </Box>

        {/* System status */}
        <Box sx={{ display: 'flex', alignItems: 'center', gap: 1 }}>
          <Box
            sx={{
              width: 10,
              height: 10,
              borderRadius: '50%',
              backgroundColor: online ? '#2E7D32' : '#C62828',
              animation: online ? 'pulse 2s infinite' : 'none',
              '@keyframes pulse': {
                '0%': { boxShadow: '0 0 0 0 rgba(46,125,50,0.6)' },
                '70%': { boxShadow: '0 0 0 6px rgba(46,125,50,0)' },
                '100%': { boxShadow: '0 0 0 0 rgba(46,125,50,0)' },
              },
            }}
          />
          <Typography variant="body2" sx={{ color: online ? '#2E7D32' : '#C62828', fontWeight: 500 }}>
            {online ? 'System Online' : 'System Offline'}
          </Typography>
        </Box>
      </Toolbar>
    </AppBar>
  );
}
