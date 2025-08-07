import React from 'react';
import { Box, Typography } from '@mui/material';
import { useParams } from 'react-router-dom';

const CustomerDetail: React.FC = () => {
  const { id } = useParams<{ id: string }>();

  return (
    <Box>
      <Typography variant="h4" gutterBottom>
        Customer Detail - ID: {id}
      </Typography>
      <Typography variant="body1">
        Customer detail page will show comprehensive information about the customer, 
        including accounts, loans, transactions, and payment history.
      </Typography>
    </Box>
  );
};

export default CustomerDetail;