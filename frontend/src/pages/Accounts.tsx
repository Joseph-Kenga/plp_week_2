import React from 'react';
import { Box, Typography, Card, CardContent } from '@mui/material';

const Accounts: React.FC = () => {
  return (
    <Box>
      <Typography variant="h4" gutterBottom>
        Account Management
      </Typography>
      <Card>
        <CardContent>
          <Typography variant="body1">
            This page will manage savings accounts, current accounts, and other account types.
            Features will include account opening, balance management, interest calculations,
            and account statements.
          </Typography>
        </CardContent>
      </Card>
    </Box>
  );
};

export default Accounts;