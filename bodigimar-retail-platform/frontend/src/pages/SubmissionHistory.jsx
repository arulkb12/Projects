import React, { useEffect, useState, useCallback } from 'react';
import Box from '@mui/material/Box';
import Typography from '@mui/material/Typography';
import Paper from '@mui/material/Paper';
import Table from '@mui/material/Table';
import TableBody from '@mui/material/TableBody';
import TableCell from '@mui/material/TableCell';
import TableContainer from '@mui/material/TableContainer';
import TableHead from '@mui/material/TableHead';
import TableRow from '@mui/material/TableRow';
import TablePagination from '@mui/material/TablePagination';
import TextField from '@mui/material/TextField';
import MenuItem from '@mui/material/MenuItem';
import Grid from '@mui/material/Grid';
import IconButton from '@mui/material/IconButton';
import Collapse from '@mui/material/Collapse';
import Chip from '@mui/material/Chip';
import CheckIcon from '@mui/icons-material/Check';
import CloseIcon from '@mui/icons-material/Close';
import RefreshIcon from '@mui/icons-material/Refresh';
import KeyboardArrowDownIcon from '@mui/icons-material/KeyboardArrowDown';
import KeyboardArrowUpIcon from '@mui/icons-material/KeyboardArrowUp';
import StatusBadge from '../components/Common/StatusBadge';
import apiClient from '../api/client';

const TYPE_OPTIONS = ['', 'store', 'offer', 'campaign'];
const STATUS_OPTIONS = ['', 'pending', 'processing', 'completed', 'failed'];

function SubmissionRow({ row }) {
  const [open, setOpen] = useState(false);

  return (
    <>
      <TableRow hover sx={{ '& > *': { borderBottom: 'unset' } }}>
        <TableCell>
          <IconButton size="small" onClick={() => setOpen(!open)}>
            {open ? <KeyboardArrowUpIcon /> : <KeyboardArrowDownIcon />}
          </IconButton>
        </TableCell>
        <TableCell sx={{ fontFamily: 'monospace', fontSize: '0.8rem' }}>
          {row.job_id?.substring(0, 8)}...
        </TableCell>
        <TableCell>
          <Chip label={row.submission_type} size="small" variant="outlined" sx={{ textTransform: 'capitalize' }} />
        </TableCell>
        <TableCell>{row.retailer_name || '—'}</TableCell>
        <TableCell><StatusBadge status={row.status} /></TableCell>
        <TableCell>
          {row.email_sent
            ? <CheckIcon sx={{ color: '#2E7D32', fontSize: 18 }} />
            : <CloseIcon sx={{ color: '#bbb', fontSize: 18 }} />}
        </TableCell>
        <TableCell sx={{ fontSize: '0.8rem', color: '#666' }}>
          {row.created_at ? new Date(row.created_at).toLocaleString('de-DE') : '—'}
        </TableCell>
      </TableRow>
      <TableRow>
        <TableCell colSpan={7} sx={{ py: 0 }}>
          <Collapse in={open} timeout="auto" unmountOnExit>
            <Box sx={{ p: 2, backgroundColor: '#F4F6F9' }}>
              <Typography variant="caption" sx={{ fontWeight: 600, display: 'block', mb: 1 }}>
                Agent Log:
              </Typography>
              <Box
                component="pre"
                sx={{
                  fontSize: '0.75rem',
                  backgroundColor: '#1e1e1e',
                  color: '#d4d4d4',
                  p: 2,
                  borderRadius: 1,
                  overflow: 'auto',
                  maxHeight: 300,
                  whiteSpace: 'pre-wrap',
                  wordBreak: 'break-word',
                }}
              >
                {row.agent_log || 'No log available.'}
              </Box>
            </Box>
          </Collapse>
        </TableCell>
      </TableRow>
    </>
  );
}

export default function SubmissionHistory() {
  const [submissions, setSubmissions] = useState([]);
  const [total, setTotal] = useState(0);
  const [page, setPage] = useState(0);
  const [filterType, setFilterType] = useState('');
  const [filterStatus, setFilterStatus] = useState('');
  const [filterRetailer, setFilterRetailer] = useState('');

  const fetchSubmissions = useCallback(async () => {
    try {
      const params = { page: page + 1, limit: 20 };
      if (filterType) params.submission_type = filterType;
      if (filterStatus) params.status = filterStatus;
      if (filterRetailer) params.retailer_name = filterRetailer;
      const resp = await apiClient.get('/api/submissions', { params });
      setSubmissions(resp.data.items || []);
      setTotal(resp.data.total || 0);
    } catch {}
  }, [page, filterType, filterStatus, filterRetailer]);

  useEffect(() => {
    fetchSubmissions();
  }, [fetchSubmissions]);

  return (
    <Box>
      <Box sx={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', mb: 3 }}>
        <Typography variant="h5" sx={{ fontWeight: 700 }}>Submission History</Typography>
        <IconButton onClick={fetchSubmissions} title="Refresh">
          <RefreshIcon />
        </IconButton>
      </Box>

      {/* Filters */}
      <Paper sx={{ p: 2, mb: 2 }}>
        <Grid container spacing={2}>
          <Grid item xs={12} sm={4}>
            <TextField
              fullWidth select size="small" label="Type" value={filterType}
              onChange={(e) => setFilterType(e.target.value)}
            >
              {TYPE_OPTIONS.map((t) => (
                <MenuItem key={t} value={t}>{t || 'All Types'}</MenuItem>
              ))}
            </TextField>
          </Grid>
          <Grid item xs={12} sm={4}>
            <TextField
              fullWidth select size="small" label="Status" value={filterStatus}
              onChange={(e) => setFilterStatus(e.target.value)}
            >
              {STATUS_OPTIONS.map((s) => (
                <MenuItem key={s} value={s}>{s || 'All Statuses'}</MenuItem>
              ))}
            </TextField>
          </Grid>
          <Grid item xs={12} sm={4}>
            <TextField
              fullWidth size="small" label="Retailer Name" value={filterRetailer}
              onChange={(e) => setFilterRetailer(e.target.value)}
              placeholder="Search by retailer..."
            />
          </Grid>
        </Grid>
      </Paper>

      <Paper>
        <TableContainer>
          <Table size="small">
            <TableHead>
              <TableRow sx={{ backgroundColor: '#F4F6F9' }}>
                <TableCell width={40} />
                <TableCell><strong>Job ID</strong></TableCell>
                <TableCell><strong>Type</strong></TableCell>
                <TableCell><strong>Retailer</strong></TableCell>
                <TableCell><strong>Status</strong></TableCell>
                <TableCell><strong>Email Sent</strong></TableCell>
                <TableCell><strong>Submitted At</strong></TableCell>
              </TableRow>
            </TableHead>
            <TableBody>
              {submissions.length === 0 ? (
                <TableRow>
                  <TableCell colSpan={7} align="center" sx={{ color: '#999', py: 4 }}>
                    No submissions found
                  </TableCell>
                </TableRow>
              ) : (
                submissions.map((sub) => (
                  <SubmissionRow key={sub.job_id} row={sub} />
                ))
              )}
            </TableBody>
          </Table>
        </TableContainer>
        <TablePagination
          component="div"
          count={total}
          page={page}
          onPageChange={(_, newPage) => setPage(newPage)}
          rowsPerPage={20}
          rowsPerPageOptions={[20]}
        />
      </Paper>
    </Box>
  );
}
