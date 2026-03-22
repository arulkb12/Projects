import React, { useEffect, useState, useCallback } from 'react';
import Grid from '@mui/material/Grid';
import Card from '@mui/material/Card';
import CardContent from '@mui/material/CardContent';
import Typography from '@mui/material/Typography';
import Box from '@mui/material/Box';
import Table from '@mui/material/Table';
import TableBody from '@mui/material/TableBody';
import TableCell from '@mui/material/TableCell';
import TableContainer from '@mui/material/TableContainer';
import TableHead from '@mui/material/TableHead';
import TableRow from '@mui/material/TableRow';
import Paper from '@mui/material/Paper';
import StorefrontIcon from '@mui/icons-material/Storefront';
import LocalOfferIcon from '@mui/icons-material/LocalOffer';
import CampaignIcon from '@mui/icons-material/Campaign';
import HistoryIcon from '@mui/icons-material/History';
import StatusBadge from '../components/Common/StatusBadge';
import { getStores, getOffers, getCampaigns } from '../api/client';
import apiClient from '../api/client';

function SummaryCard({ title, value, icon, color }) {
  return (
    <Card sx={{ height: '100%' }}>
      <CardContent>
        <Box sx={{ display: 'flex', alignItems: 'center', justifyContent: 'space-between' }}>
          <Box>
            <Typography variant="body2" color="text.secondary">{title}</Typography>
            <Typography variant="h4" sx={{ fontWeight: 700, color }}>
              {value ?? '—'}
            </Typography>
          </Box>
          <Box sx={{ color, opacity: 0.8 }}>{icon}</Box>
        </Box>
      </CardContent>
    </Card>
  );
}

function timeAgo(dateStr) {
  if (!dateStr) return '';
  const diff = Math.floor((Date.now() - new Date(dateStr)) / 1000);
  if (diff < 60) return `${diff}s ago`;
  if (diff < 3600) return `${Math.floor(diff / 60)}m ago`;
  if (diff < 86400) return `${Math.floor(diff / 3600)}h ago`;
  return `${Math.floor(diff / 86400)}d ago`;
}

export default function Dashboard() {
  const [stats, setStats] = useState({ stores: null, offers: null, campaigns: null, today: null });
  const [recentSubmissions, setRecentSubmissions] = useState([]);

  const fetchData = useCallback(async () => {
    try {
      const [storesData, offersData, campaignsData] = await Promise.all([
        getStores(1, 1),
        getOffers(1, 1),
        getCampaigns(1, 1),
      ]);
      setStats({
        stores: storesData.total,
        offers: offersData.total,
        campaigns: campaignsData.total,
      });
    } catch {}

    try {
      const resp = await apiClient.get('/api/submissions', { params: { page: 1, limit: 10 } });
      setRecentSubmissions(resp.data.items || []);
    } catch {}
  }, []);

  useEffect(() => {
    fetchData();
    const interval = setInterval(fetchData, 30000);
    return () => clearInterval(interval);
  }, [fetchData]);

  return (
    <Box>
      <Typography variant="h5" sx={{ mb: 3, fontWeight: 700 }}>Dashboard</Typography>

      <Grid container spacing={3} sx={{ mb: 4 }}>
        <Grid item xs={12} sm={6} md={3}>
          <SummaryCard title="Total Stores" value={stats.stores} icon={<StorefrontIcon fontSize="large" />} color="#2C5F8A" />
        </Grid>
        <Grid item xs={12} sm={6} md={3}>
          <SummaryCard title="Active Offers" value={stats.offers} icon={<LocalOfferIcon fontSize="large" />} color="#E8A020" />
        </Grid>
        <Grid item xs={12} sm={6} md={3}>
          <SummaryCard title="Campaigns" value={stats.campaigns} icon={<CampaignIcon fontSize="large" />} color="#2E7D32" />
        </Grid>
        <Grid item xs={12} sm={6} md={3}>
          <SummaryCard title="Today's Submissions" value={stats.today ?? 0} icon={<HistoryIcon fontSize="large" />} color="#7B1FA2" />
        </Grid>
      </Grid>

      <Paper>
        <Box sx={{ p: 2, borderBottom: '1px solid #e0e0e0' }}>
          <Typography variant="subtitle1" sx={{ fontWeight: 600 }}>Recent Submissions</Typography>
        </Box>
        <TableContainer>
          <Table size="small">
            <TableHead>
              <TableRow sx={{ backgroundColor: '#F4F6F9' }}>
                <TableCell><strong>Type</strong></TableCell>
                <TableCell><strong>Retailer</strong></TableCell>
                <TableCell><strong>Status</strong></TableCell>
                <TableCell><strong>Time</strong></TableCell>
              </TableRow>
            </TableHead>
            <TableBody>
              {recentSubmissions.length === 0 ? (
                <TableRow>
                  <TableCell colSpan={4} align="center" sx={{ color: '#999', py: 4 }}>
                    No submissions yet
                  </TableCell>
                </TableRow>
              ) : (
                recentSubmissions.map((sub) => (
                  <TableRow key={sub.job_id} hover>
                    <TableCell sx={{ textTransform: 'capitalize' }}>{sub.submission_type}</TableCell>
                    <TableCell>{sub.retailer_name || '—'}</TableCell>
                    <TableCell><StatusBadge status={sub.status} /></TableCell>
                    <TableCell>{timeAgo(sub.created_at)}</TableCell>
                  </TableRow>
                ))
              )}
            </TableBody>
          </Table>
        </TableContainer>
      </Paper>
    </Box>
  );
}
