import React from 'react';
import { BrowserRouter, Routes, Route } from 'react-router-dom';
import { ThemeProvider } from '@mui/material/styles';
import CssBaseline from '@mui/material/CssBaseline';
import Box from '@mui/material/Box';
import { ToastContainer } from 'react-toastify';
import 'react-toastify/dist/ReactToastify.css';

import theme from './theme';
import Navbar from './components/Layout/Navbar';
import Sidebar from './components/Layout/Sidebar';
import Dashboard from './pages/Dashboard';
import StoreSubmission from './pages/StoreSubmission';
import OfferSubmission from './pages/OfferSubmission';
import CampaignSubmission from './pages/CampaignSubmission';
import SubmissionHistory from './pages/SubmissionHistory';

const DRAWER_WIDTH = 240;

function Layout({ children }) {
  return (
    <Box sx={{ display: 'flex' }}>
      <Navbar />
      <Sidebar />
      <Box
        component="main"
        sx={{
          flexGrow: 1,
          p: 3,
          mt: '64px',
          ml: `${DRAWER_WIDTH}px`,
          minHeight: 'calc(100vh - 64px)',
          backgroundColor: 'background.default',
        }}
      >
        {children}
      </Box>
    </Box>
  );
}

export default function App() {
  return (
    <ThemeProvider theme={theme}>
      <CssBaseline />
      <BrowserRouter>
        <Layout>
          <Routes>
            <Route path="/" element={<Dashboard />} />
            <Route path="/store" element={<StoreSubmission />} />
            <Route path="/offer" element={<OfferSubmission />} />
            <Route path="/campaign" element={<CampaignSubmission />} />
            <Route path="/history" element={<SubmissionHistory />} />
          </Routes>
        </Layout>
        <ToastContainer position="top-right" autoClose={4000} />
      </BrowserRouter>
    </ThemeProvider>
  );
}
