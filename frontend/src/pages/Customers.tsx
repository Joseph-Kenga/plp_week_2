import React, { useState, useEffect } from 'react';
import {
  Box,
  Typography,
  Button,
  Card,
  CardContent,
  TextField,
  InputAdornment,
  Fab,
  Dialog,
  DialogTitle,
  DialogContent,
  DialogActions,
  Grid,
  MenuItem,
} from '@mui/material';
import { DataGrid, GridColDef, GridRowParams } from '@mui/x-data-grid';
import { Search, Add, Visibility, Edit } from '@mui/icons-material';
import { useNavigate } from 'react-router-dom';

// Mock customer data
const mockCustomers = [
  {
    id: 1,
    customer_id: 'CUST000001',
    full_name: 'John Doe',
    age: 35,
    primary_phone: '+91 9876543210',
    email: 'john.doe@email.com',
    city: 'Mumbai',
    category_name: 'Regular',
    is_active: true,
    created_at: '2024-01-15',
  },
  {
    id: 2,
    customer_id: 'CUST000002',
    full_name: 'Jane Smith',
    age: 28,
    primary_phone: '+91 9876543211',
    email: 'jane.smith@email.com',
    city: 'Delhi',
    category_name: 'Premium',
    is_active: true,
    created_at: '2024-01-16',
  },
  {
    id: 3,
    customer_id: 'CUST000003',
    full_name: 'Mike Johnson',
    age: 42,
    primary_phone: '+91 9876543212',
    email: 'mike.johnson@email.com',
    city: 'Bangalore',
    category_name: 'Regular',
    is_active: false,
    created_at: '2024-01-17',
  },
];

const Customers: React.FC = () => {
  const navigate = useNavigate();
  const [customers, setCustomers] = useState(mockCustomers);
  const [loading, setLoading] = useState(false);
  const [searchTerm, setSearchTerm] = useState('');
  const [openDialog, setOpenDialog] = useState(false);
  const [newCustomer, setNewCustomer] = useState({
    first_name: '',
    last_name: '',
    primary_phone: '',
    email: '',
    city: '',
    gender: '',
    date_of_birth: '',
  });

  const columns: GridColDef[] = [
    { field: 'customer_id', headerName: 'Customer ID', width: 130 },
    { field: 'full_name', headerName: 'Full Name', width: 200 },
    { field: 'age', headerName: 'Age', width: 80 },
    { field: 'primary_phone', headerName: 'Phone', width: 150 },
    { field: 'email', headerName: 'Email', width: 200 },
    { field: 'city', headerName: 'City', width: 120 },
    { field: 'category_name', headerName: 'Category', width: 120 },
    {
      field: 'is_active',
      headerName: 'Status',
      width: 100,
      renderCell: (params) => (
        <span style={{ color: params.value ? 'green' : 'red' }}>
          {params.value ? 'Active' : 'Inactive'}
        </span>
      ),
    },
    {
      field: 'actions',
      headerName: 'Actions',
      width: 150,
      renderCell: (params) => (
        <Box>
          <Button
            size="small"
            startIcon={<Visibility />}
            onClick={() => navigate(`/customers/${params.row.id}`)}
            sx={{ mr: 1 }}
          >
            View
          </Button>
          <Button
            size="small"
            startIcon={<Edit />}
            onClick={() => handleEdit(params.row.id)}
          >
            Edit
          </Button>
        </Box>
      ),
    },
  ];

  const handleEdit = (customerId: number) => {
    // Handle edit customer
    console.log('Edit customer:', customerId);
  };

  const handleAddCustomer = () => {
    // Handle add customer
    console.log('Add customer:', newCustomer);
    setOpenDialog(false);
    // Reset form
    setNewCustomer({
      first_name: '',
      last_name: '',
      primary_phone: '',
      email: '',
      city: '',
      gender: '',
      date_of_birth: '',
    });
  };

  const filteredCustomers = customers.filter(customer =>
    customer.full_name.toLowerCase().includes(searchTerm.toLowerCase()) ||
    customer.customer_id.toLowerCase().includes(searchTerm.toLowerCase()) ||
    customer.primary_phone.includes(searchTerm) ||
    customer.email.toLowerCase().includes(searchTerm.toLowerCase())
  );

  return (
    <Box sx={{ flexGrow: 1 }}>
      <Box sx={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', mb: 3 }}>
        <Typography variant="h4" gutterBottom>
          Customers
        </Typography>
        <Button
          variant="contained"
          startIcon={<Add />}
          onClick={() => setOpenDialog(true)}
        >
          Add Customer
        </Button>
      </Box>

      <Card>
        <CardContent>
          <Box sx={{ mb: 2 }}>
            <TextField
              fullWidth
              placeholder="Search customers..."
              value={searchTerm}
              onChange={(e) => setSearchTerm(e.target.value)}
              InputProps={{
                startAdornment: (
                  <InputAdornment position="start">
                    <Search />
                  </InputAdornment>
                ),
              }}
            />
          </Box>

          <DataGrid
            rows={filteredCustomers}
            columns={columns}
            pageSize={10}
            rowsPerPageOptions={[10, 25, 50]}
            loading={loading}
            autoHeight
            disableSelectionOnClick
            sx={{ mt: 2 }}
          />
        </CardContent>
      </Card>

      {/* Add Customer Dialog */}
      <Dialog open={openDialog} onClose={() => setOpenDialog(false)} maxWidth="md" fullWidth>
        <DialogTitle>Add New Customer</DialogTitle>
        <DialogContent>
          <Grid container spacing={2} sx={{ mt: 1 }}>
            <Grid item xs={12} sm={6}>
              <TextField
                fullWidth
                label="First Name"
                value={newCustomer.first_name}
                onChange={(e) => setNewCustomer({ ...newCustomer, first_name: e.target.value })}
                required
              />
            </Grid>
            <Grid item xs={12} sm={6}>
              <TextField
                fullWidth
                label="Last Name"
                value={newCustomer.last_name}
                onChange={(e) => setNewCustomer({ ...newCustomer, last_name: e.target.value })}
                required
              />
            </Grid>
            <Grid item xs={12} sm={6}>
              <TextField
                fullWidth
                label="Phone Number"
                value={newCustomer.primary_phone}
                onChange={(e) => setNewCustomer({ ...newCustomer, primary_phone: e.target.value })}
                required
              />
            </Grid>
            <Grid item xs={12} sm={6}>
              <TextField
                fullWidth
                label="Email"
                type="email"
                value={newCustomer.email}
                onChange={(e) => setNewCustomer({ ...newCustomer, email: e.target.value })}
              />
            </Grid>
            <Grid item xs={12} sm={6}>
              <TextField
                fullWidth
                label="City"
                value={newCustomer.city}
                onChange={(e) => setNewCustomer({ ...newCustomer, city: e.target.value })}
                required
              />
            </Grid>
            <Grid item xs={12} sm={6}>
              <TextField
                fullWidth
                select
                label="Gender"
                value={newCustomer.gender}
                onChange={(e) => setNewCustomer({ ...newCustomer, gender: e.target.value })}
                required
              >
                <MenuItem value="M">Male</MenuItem>
                <MenuItem value="F">Female</MenuItem>
                <MenuItem value="O">Other</MenuItem>
              </TextField>
            </Grid>
            <Grid item xs={12} sm={6}>
              <TextField
                fullWidth
                label="Date of Birth"
                type="date"
                value={newCustomer.date_of_birth}
                onChange={(e) => setNewCustomer({ ...newCustomer, date_of_birth: e.target.value })}
                InputLabelProps={{ shrink: true }}
                required
              />
            </Grid>
          </Grid>
        </DialogContent>
        <DialogActions>
          <Button onClick={() => setOpenDialog(false)}>Cancel</Button>
          <Button variant="contained" onClick={handleAddCustomer}>
            Add Customer
          </Button>
        </DialogActions>
      </Dialog>
    </Box>
  );
};

export default Customers;